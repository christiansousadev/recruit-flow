from celery import Celery
app = Celery("recruit_flow")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()
