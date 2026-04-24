from pymongo import MongoClient

client = MongoClient("mongodb://localhost:27017")

db = client["medication_db"]

users_collection = db["users"]
prescriptions_collection = db["prescriptions"]
reminders_collection = db["reminders"]