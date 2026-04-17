import os
from celery import Celery
from dotenv import load_dotenv
from celery.schedules import crontab

load_dotenv()

celery = Celery(
    "worker",
    broker=os.getenv("REDIS_URL"),
    backend=os.getenv("REDIS_URL"),
    # ДОБАВЬ ЭТУ СТРОКУ НИЖЕ:
    include=['app.tasks'] 
)

# celery.conf.task_routes = {"app.tasks.*": "main-queue"}


celery.conf.beat_schedule = {
    "check-prices-every-30-minutes": {
        "task": "app.tasks.check_all_prices", 
        "schedule": crontab(minute="*"), 
    },
}