from pymongo import MongoClient

MONGO_URI = "mongodb://localhost:27017"
client = MongoClient(MONGO_URI)

db = client["medication_system"]

prescriptions_collection = db["prescriptions"]


def save_record(data):
    result = prescriptions_collection.insert_one(data)
    data["_id"] = result.inserted_id
    return data