"""
Настройка периодических задач для Celery Beat
"""
from celery.schedules import crontab

CELERY_BEAT_SCHEDULE = {
    'fetch-instagram-leads': {
        'task': 'crm.tasks.fetch_instagram_leads',
        'schedule': crontab(minute='*/30'),  # Каждые 30 минут
    },
    'cleanup-old-instagram-leads': {
        'task': 'crm.tasks.cleanup_old_instagram_leads',
        'schedule': crontab(hour=2, minute=0),  # Каждый день в 2:00
    },
}
