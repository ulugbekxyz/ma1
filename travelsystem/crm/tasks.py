"""
Celery задачи для CRM системы
"""
from celery import shared_task
from django.conf import settings
from .utils import get_instagram_leads
import logging

logger = logging.getLogger(__name__)


@shared_task
def fetch_instagram_leads():
    """
    Периодическая задача для получения лидов из Instagram
    Выполняется каждые 30 минут
    """
    try:
        result = get_instagram_leads()
        
        if result['success']:
            logger.info(f"Instagram лиды получены: {result['new_leads']} новых")
            return f"Получено {result['new_leads']} новых лидов из Instagram"
        else:
            logger.error(f"Ошибка получения Instagram лидов: {result['error']}")
            return f"Ошибка: {result['error']}"
            
    except Exception as e:
        logger.error(f"Ошибка в задаче fetch_instagram_leads: {str(e)}")
        return f"Ошибка: {str(e)}"


@shared_task
def cleanup_old_instagram_leads():
    """
    Очистка старых обработанных лидов (старше 90 дней)
    """
    from datetime import datetime, timedelta
    from .models import InstagramLead
    
    try:
        cutoff_date = datetime.now() - timedelta(days=90)
        deleted_count = InstagramLead.objects.filter(
            processed=True,
            received_at__lt=cutoff_date
        ).delete()[0]
        
        logger.info(f"Удалено {deleted_count} старых Instagram лидов")
        return f"Удалено {deleted_count} старых лидов"
        
    except Exception as e:
        logger.error(f"Ошибка в задаче cleanup_old_instagram_leads: {str(e)}")
        return f"Ошибка: {str(e)}"

