from motor.motor_asyncio import AsyncIOMotorClient

MONGO_URL = "mongodb://localhost:27017"

client = AsyncIOMotorClient(MONGO_URL)
db = client["medication_system"]

users_collection = db["users"]
prescriptions_collection = db["prescriptions"]