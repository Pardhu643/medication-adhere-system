import pyttsx3
from datetime import datetime, timedelta
import threading
from pymongo import MongoClient
from bson import ObjectId
import os
import smtplib
from email.mime.text import MIMEText

# ================= DB =================
client = MongoClient("mongodb://localhost:27017")
db = client["medication_system"]

reminders_collection = db["reminders"]
users_collection = db["users"]

# ================= ENV =================
EMAIL_SENDER = os.getenv("EMAIL_SENDER")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")

if not EMAIL_SENDER or not EMAIL_PASSWORD:
    print("⚠️ Email credentials not set")

# ================= SAFE TTS =================
def speak(text):
    try:
        engine = pyttsx3.init()
        engine.say(text)
        engine.runAndWait()
    except Exception as e:
        print("TTS Error:", e)

# ================= EMAIL =================
def send_email(to_email, message):
    try:
        if not EMAIL_SENDER or not EMAIL_PASSWORD:
            print("⚠️ Email skipped (no credentials)")
            return

        msg = MIMEText(message)
        msg["Subject"] = "Medication Reminder"
        msg["From"] = EMAIL_SENDER
        msg["To"] = to_email

        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()
        server.login(EMAIL_SENDER, EMAIL_PASSWORD)
        server.sendmail(EMAIL_SENDER, to_email, msg.as_string())
        server.quit()

        print(f"📧 Email sent to {to_email}")

    except Exception as e:
        print("Email Error:", e)

# ================= SAFE OBJECTID =================
def safe_object_id(id_val):
    if isinstance(id_val, ObjectId):
        return id_val
    try:
        return ObjectId(id_val)
    except:
        return None

# ================= PARSE DURATION =================
def parse_duration(duration_str):
    if not duration_str:
        return 5

    try:
        if "day" in duration_str:
            return int(duration_str.split()[0])
        if "week" in duration_str:
            return int(duration_str.split()[0]) * 7
    except:
        pass

    return 5

# ================= SAVE REMINDER =================
def schedule_reminder(user_id, user_email, med):
    user_id = safe_object_id(user_id)
    if not user_id:
        print("❌ Invalid user_id")
        return

    duration_days = parse_duration(med.get("duration"))

    # 🔥 FIX: if schedule empty → default
    schedule = med.get("schedule", [])
    if not schedule:
        schedule = ["09:00"]

    reminder = {
        "user_id": user_id,
        "email": user_email,  # ✅ store email directly
        "medicine": med["brand"],
        "schedule": schedule,
        "start_date": datetime.utcnow(),
        "end_date": datetime.utcnow() + timedelta(days=duration_days),
        "created_at": datetime.utcnow(),
        "active": True
    }

    reminders_collection.insert_one(reminder)
    print(f"✅ Reminder saved for {med['brand']}")

# ================= TIME MATCH (SMART ±1 min) =================
def is_time_match(schedule_time):
    try:
        now = datetime.now()
        scheduled = datetime.strptime(schedule_time, "%H:%M")

        return (
            now.hour == scheduled.hour and
            abs(now.minute - scheduled.minute) <= 1
        )
    except:
        return False

# ================= REMINDER JOB =================
def reminder_job():
    print("⏰ Running reminder job...")

    now = datetime.utcnow()
    reminders = reminders_collection.find({"active": True})

    for reminder in reminders:

        # 🔥 Expiry check
        if now > reminder["end_date"]:
            reminders_collection.update_one(
                {"_id": reminder["_id"]},
                {"$set": {"active": False}}
            )
            print(f"⛔ Expired: {reminder['medicine']}")
            continue

        # 🔥 Time check
        for sched in reminder.get("schedule", []):

            if not is_time_match(sched):
                continue

            message = f"Reminder: Please take {reminder['medicine']}"

            print(f"🔔 Triggering for {reminder.get('email')} - {reminder['medicine']}")

            # 🔊 Voice (local machine)
            threading.Thread(target=speak, args=(message,)).start()

            # 📧 Email (direct from reminder)
            if reminder.get("email"):
                threading.Thread(
                    target=send_email,
                    args=(reminder["email"], message)
                ).start()

# ================= GET REMINDERS =================
def get_reminders(user_id):
    user_id = safe_object_id(user_id)
    if not user_id:
        return []

    reminders = reminders_collection.find({"user_id": user_id})

    result = []
    for r in reminders:
        r["_id"] = str(r["_id"])
        r["user_id"] = str(r["user_id"])
        result.append(r)

    return result