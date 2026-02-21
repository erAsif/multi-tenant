import os
from celery import Celery
from celery.schedules import crontab

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "multitenant.settings")

app = Celery("multitenant")

app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()


CELERY_BEAT_SCHEDULE = {
    "increase-feature-usage-every-30-days": {
        "task": "yourapp.tasks.increase_all_feature_usage_monthly",
        "schedule": crontab(day_of_month="*/30", hour=0, minute=0),
    },
}