"""
Luxmate Celery application.

Standard Celery-Django integration:
    - Points at backend.settings
    - Configured via CELERY_* namespace in settings
    - Imported in backend/__init__.py as celery_app
"""

import os

from celery import Celery

# Set the default Django settings module for the 'celery' program.
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "backend.settings")

app = Celery("backend")

# namespace='CELERY' means all celery config keys have a CELERY_ prefix.
app.config_from_object("django.conf:settings", namespace="CELERY")

# Load task modules from all registered Django apps.
app.autodiscover_tasks()


@app.task(bind=True)
def debug_task(self):
    print(f"Request: {self.request!r}")