from fastapi import APIRouter, HTTPException
from app.db.mongodb import users_collection
from app.models.user import UserCreate, UserLogin
from passlib.context import CryptContext
from jose import jwt
from app.services.email import send_email  # ✅ EMAIL SERVICE
import datetime

router = APIRouter()

# ================= CONFIG =================
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

SECRET_KEY = "SUPER_SECRET_KEY"
ALGORITHM = "HS256"


# ================= PASSWORD =================
def hash_password(password: str):
    password = password[:72]  # ✅ bcrypt limit fix
    return pwd_context.hash(password)


def verify_password(password: str, hashed: str):
    password = password[:72]
    return pwd_context.verify(password, hashed)


# ================= TOKEN =================
def create_token(data: dict):
    payload = data.copy()
    payload["exp"] = datetime.datetime.utcnow() + datetime.timedelta(days=1)
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


# ================= REGISTER =================
@router.post("/register")
async def register(user: UserCreate):
    existing = await users_collection.find_one({"email": user.email})
    if existing:
        raise HTTPException(status_code=400, detail="User already exists")

    user_dict = user.dict()
    user_dict["password"] = hash_password(user.password)

    result = await users_collection.insert_one(user_dict)

    return {
        "message": "User registered successfully",
        "user_id": str(result.inserted_id)
    }


# ================= LOGIN =================
@router.post("/login")
async def login(user: UserLogin):
    db_user = await users_collection.find_one({"email": user.email})

    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")

    if not verify_password(user.password, db_user["password"]):
        raise HTTPException(status_code=401, detail="Invalid password")

    # ✅ CREATE TOKEN
    token = create_token({
        "email": db_user["email"],
        "user_id": str(db_user["_id"])
    })

    # ✅ SEND LOGIN EMAIL
    try:
        send_email(
            db_user["email"],
            f"Hello {db_user.get('name')}, you have successfully logged in."
        )
    except Exception as e:
        print("⚠️ Email failed:", e)

    return {
        "message": "Login successful",
        "access_token": token,
        "user_id": str(db_user["_id"]),
        "name": db_user.get("name"),
        "email": db_user.get("email")
    }