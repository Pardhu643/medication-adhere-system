from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes import auth, prescription
from app.services.reminder import reminder_job

from apscheduler.schedulers.background import BackgroundScheduler

app = FastAPI()

# ✅ CORS FIX (VERY IMPORTANT)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # your frontend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(auth.router, prefix="/auth", tags=["Auth"])
app.include_router(prescription.router, tags=["Prescription"])


# ================= SCHEDULER =================
scheduler = BackgroundScheduler()


@app.on_event("startup")
def start_scheduler():
    print("🚀 Starting scheduler...")

    scheduler.add_job(
        reminder_job,
        "interval",
        minutes=1,
        max_instances=1,
        coalesce=True
    )

    scheduler.start()


@app.on_event("shutdown")
def shutdown_scheduler():
    print("🛑 Shutting down scheduler...")
    scheduler.shutdown()