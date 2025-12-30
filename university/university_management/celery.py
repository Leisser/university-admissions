"""
Celery configuration for University Management System.
"""
import os
from celery import Celery
from django.conf import settings

# Set the default Django settings module for the 'celery' program.
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'university_management.settings')

app = Celery('university_management')

# Using a string here means the worker doesn't have to serialize
# the configuration object to child processes.
app.config_from_object('django.conf:settings', namespace='CELERY')

# Load task modules from all registered Django apps.
app.autodiscover_tasks()

# Celery Beat Schedule
app.conf.beat_schedule = {
    # Daily Analytics Generation
    'generate-daily-analytics': {
        'task': 'admissions.tasks.generate_daily_analytics',
        'schedule': 60.0 * 60.0 * 24.0,  # Every 24 hours
        'options': {'queue': 'analytics'}
    },
    
    # Send Deadline Reminders
    'send-deadline-reminders': {
        'task': 'admissions.tasks.send_deadline_reminders',
        'schedule': 60.0 * 60.0,  # Every hour
        'options': {'queue': 'notifications'}
    },
    
    # Cleanup Old Files
    'cleanup-old-files': {
        'task': 'core.tasks.cleanup_old_files',
        'schedule': 60.0 * 60.0 * 24.0 * 7,  # Every week
        'options': {'queue': 'maintenance'}
    },
    
    # Generate Weekly Reports
    'generate-weekly-reports': {
        'task': 'admissions.tasks.generate_weekly_reports',
        'schedule': 60.0 * 60.0 * 24.0 * 7,  # Every week
        'options': {'queue': 'reports'}
    },
    
    # Sync with External Systems
    'sync-external-systems': {
        'task': 'admissions.tasks.sync_external_systems',
        'schedule': 60.0 * 30.0,  # Every 30 minutes
        'options': {'queue': 'integrations'}
    },
    
    # Process Pending Notifications
    'process-pending-notifications': {
        'task': 'admissions.tasks.process_pending_notifications',
        'schedule': 60.0 * 5.0,  # Every 5 minutes
        'options': {'queue': 'notifications'}
    },
    
    # Health Check
    'health-check': {
        'task': 'core.tasks.health_check',
        'schedule': 60.0 * 5.0,  # Every 5 minutes
        'options': {'queue': 'monitoring'}
    },
    
    # Automated Application Processing
    'auto-process-applications': {
        'task': 'admissions.tasks.auto_process_qualified_applications',
        'schedule': 60.0 * 30.0,  # Every 30 minutes
        'options': {'queue': 'admissions'}
    },
    
    # Schedule Auto Processing
    'schedule-auto-processing': {
        'task': 'admissions.tasks.schedule_auto_processing',
        'schedule': 60.0 * 60.0,  # Every hour
        'options': {'queue': 'admissions'}
    },
}

# Celery Task Routes
app.conf.task_routes = {
    'admissions.tasks.*': {'queue': 'admissions'},
    'admissions.tasks.send_*': {'queue': 'notifications'},
    'admissions.tasks.generate_*': {'queue': 'analytics'},
    'finance.tasks.*': {'queue': 'finance'},
    'core.tasks.*': {'queue': 'core'},
    'core.tasks.cleanup_*': {'queue': 'maintenance'},
    'core.tasks.health_*': {'queue': 'monitoring'},
}

# Celery Task Annotations
app.conf.task_annotations = {
    'admissions.tasks.send_email_notification': {'rate_limit': '10/m'},
    'admissions.tasks.send_sms_notification': {'rate_limit': '5/m'},
    'admissions.tasks.generate_analytics': {'rate_limit': '1/h'},
    'finance.tasks.process_payment': {'rate_limit': '100/m'},
    'core.tasks.send_webhook': {'rate_limit': '50/m'},
}

# Celery Worker Configuration
app.conf.worker_prefetch_multiplier = 1
app.conf.worker_max_tasks_per_child = 1000
app.conf.worker_disable_rate_limits = False

# Celery Result Backend Configuration
app.conf.result_expires = 3600  # 1 hour
app.conf.result_cache_max = 10000
app.conf.result_backend_max_retries = 10

# Celery Task Configuration
app.conf.task_always_eager = False
app.conf.task_eager_propagates = True
app.conf.task_ignore_result = False
app.conf.task_store_eager_result = True
app.conf.task_track_started = True
app.conf.task_time_limit = 30 * 60  # 30 minutes
app.conf.task_soft_time_limit = 25 * 60  # 25 minutes

# Celery Monitoring
app.conf.worker_send_task_events = True
app.conf.task_send_sent_event = True

# Celery Error Handling
app.conf.task_acks_late = True
app.conf.task_reject_on_worker_lost = True

# Celery Serialization
app.conf.task_serializer = 'json'
app.conf.accept_content = ['json']
app.conf.result_serializer = 'json'
app.conf.timezone = 'UTC'
app.conf.enable_utc = True

@app.task(bind=True)
def debug_task(self):
    print(f'Request: {self.request!r}')
