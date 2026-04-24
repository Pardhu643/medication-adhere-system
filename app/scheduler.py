from apscheduler.schedulers.background import BackgroundScheduler
from app.services.reminder_service import reminder_job

scheduler = BackgroundScheduler()

def start_scheduler():
    scheduler.add_job(reminder_job, 'interval', minutes=1)
    scheduler.start()
