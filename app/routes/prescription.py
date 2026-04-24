from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from app.services.pipeline import process_prescription
from app.services.reminder import get_reminders, schedule_reminder
from app.db.mongo import save_record
from app.utils.auth import get_current_user

router = APIRouter()


# ================= COMMON FIX =================
def convert_objectid(data):
    """
    Recursively convert ObjectId → string
    """
    if isinstance(data, list):
        return [convert_objectid(item) for item in data]

    elif isinstance(data, dict):
        new_data = {}
        for key, value in data.items():
            if "ObjectId" in str(type(value)):
                new_data[key] = str(value)
            else:
                new_data[key] = convert_objectid(value)
        return new_data

    return data


# ================= UPLOAD PRESCRIPTION =================
@router.post("/upload-prescription")
async def upload_prescription(
    file: UploadFile = File(...),
    user_id: str = Depends(get_current_user)   # ✅ AUTO USER FROM TOKEN
):
    try:
        # 🔹 Read file
        content = await file.read()

        # 🔹 Process OCR + NLP
        result = process_prescription(content)

        # 🔹 Attach user
        result["user_id"] = user_id

        # 🔹 Save to DB
        saved_record = save_record(result)

        # 🔹 Schedule reminders
        for med in result.get("medicines", []):
            schedule_reminder(user_id, med)

        # 🔥 FIX ObjectId issue BEFORE response
        result = convert_objectid(result)

        return {
            "message": "Prescription processed successfully",
            "data": result
        }

    except Exception as e:
        print("❌ UPLOAD ERROR:", e)
        raise HTTPException(status_code=500, detail=str(e))


# ================= GET MY REMINDERS =================
@router.get("/reminders")
def get_my_reminders(
    user_id: str = Depends(get_current_user)   # ✅ AUTO USER
):
    try:
        reminders = get_reminders(user_id)

        # 🔥 FIX ObjectId issue
        reminders = convert_objectid(reminders)

        return {
            "count": len(reminders),
            "data": reminders
        }

    except Exception as e:
        print("❌ REMINDER ERROR:", e)
        raise HTTPException(status_code=500, detail=str(e))