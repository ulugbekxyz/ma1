"""
Утилиты для CRM системы
"""
import openpyxl
import xlrd
from django.conf import settings
from django.contrib.auth.models import User
from .models import Client, ExcelUpload, InstagramLead
import requests
import json
from datetime import datetime
from decimal import Decimal
import logging

logger = logging.getLogger(__name__)


def process_excel_file(file, user):
    """
    Обработка Excel файла с лидами
    """
    try:
        # Создаем запись о загрузке
        upload_record = ExcelUpload.objects.create(
            file_name=file.name,
            uploaded_by=user,
            clients_added=0,
            clients_skipped=0,
            errors=[]
        )
        
        added_count = 0
        skipped_count = 0
        errors = []
        
        # Определяем формат файла и читаем
        if file.name.endswith('.xlsx'):
            workbook = openpyxl.load_workbook(file)
            worksheet = workbook.active
            
            # Получаем заголовки
            headers = [cell.value for cell in worksheet[1]]
            
            # Проверяем наличие обязательных колонок
            if 'name' not in [h.lower() for h in headers if h]:
                return {
                    'success': False,
                    'error': 'В файле отсутствует колонка "name"'
                }
            
            if 'phone' not in [h.lower() for h in headers if h]:
                return {
                    'success': False,
                    'error': 'В файле отсутствует колонка "phone"'
                }
            
            # Находим индексы колонок
            name_col = None
            phone_col = None
            email_col = None
            
            for i, header in enumerate(headers):
                if header and header.lower() == 'name':
                    name_col = i
                elif header and header.lower() == 'phone':
                    phone_col = i
                elif header and header.lower() == 'email':
                    email_col = i
            
            # Обрабатываем строки
            for row_num in range(2, worksheet.max_row + 1):
                try:
                    row = [cell.value for cell in worksheet[row_num]]
                    
                    if len(row) <= max(name_col, phone_col, email_col or 0):
                        continue
                    
                    name = str(row[name_col]).strip() if row[name_col] else ''
                    phone = str(row[phone_col]).strip() if row[phone_col] else ''
                    email = str(row[email_col]).strip() if email_col is not None and row[email_col] else ''
                    
                    if not name or not phone:
                        skipped_count += 1
                        continue
                    
                    # Проверяем, существует ли клиент
                    existing_client = Client.objects.filter(
                        Q(phone=phone) | Q(name__iexact=name)
                    ).first()
                    
                    if existing_client:
                        skipped_count += 1
                        continue
                    
                    # Создаем нового клиента
                    client = Client.objects.create(
                        name=name,
                        phone=phone,
                        email=email if email else None
                    )
                    client.add_interaction('excel_import', f'Клиент импортирован из файла {file.name}', user)
                    added_count += 1
                    
                except Exception as e:
                    errors.append(f'Строка {row_num}: {str(e)}')
                    skipped_count += 1
        
        elif file.name.endswith('.xls'):
            workbook = xlrd.open_workbook(file_contents=file.read())
            worksheet = workbook.sheet_by_index(0)
            
            # Получаем заголовки
            headers = [worksheet.cell_value(0, col) for col in range(worksheet.ncols)]
            
            # Проверяем наличие обязательных колонок
            if 'name' not in [h.lower() for h in headers if h]:
                return {
                    'success': False,
                    'error': 'В файле отсутствует колонка "name"'
                }
            
            if 'phone' not in [h.lower() for h in headers if h]:
                return {
                    'success': False,
                    'error': 'В файле отсутствует колонка "phone"'
                }
            
            # Находим индексы колонок
            name_col = None
            phone_col = None
            email_col = None
            
            for i, header in enumerate(headers):
                if header and header.lower() == 'name':
                    name_col = i
                elif header and header.lower() == 'phone':
                    phone_col = i
                elif header and header.lower() == 'email':
                    email_col = i
            
            # Обрабатываем строки
            for row_num in range(1, worksheet.nrows):
                try:
                    name = str(worksheet.cell_value(row_num, name_col)).strip()
                    phone = str(worksheet.cell_value(row_num, phone_col)).strip()
                    email = str(worksheet.cell_value(row_num, email_col)).strip() if email_col is not None else ''
                    
                    if not name or not phone:
                        skipped_count += 1
                        continue
                    
                    # Проверяем, существует ли клиент
                    existing_client = Client.objects.filter(
                        Q(phone=phone) | Q(name__iexact=name)
                    ).first()
                    
                    if existing_client:
                        skipped_count += 1
                        continue
                    
                    # Создаем нового клиента
                    client = Client.objects.create(
                        name=name,
                        phone=phone,
                        email=email if email else None
                    )
                    client.add_interaction('excel_import', f'Клиент импортирован из файла {file.name}', user)
                    added_count += 1
                    
                except Exception as e:
                    errors.append(f'Строка {row_num + 1}: {str(e)}')
                    skipped_count += 1
        
        else:
            return {
                'success': False,
                'error': 'Неподдерживаемый формат файла'
            }
        
        # Обновляем запись о загрузке
        upload_record.clients_added = added_count
        upload_record.clients_skipped = skipped_count
        upload_record.errors = errors
        upload_record.save()
        
        return {
            'success': True,
            'added': added_count,
            'skipped': skipped_count,
            'errors': errors
        }
        
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }


def get_instagram_leads():
    """
    Получение лидов из Instagram через Graph API
    """
    access_token = settings.INSTAGRAM_ACCESS_TOKEN
    business_account_id = settings.INSTAGRAM_BUSINESS_ACCOUNT_ID
    
    if not access_token or not business_account_id:
        return {'success': False, 'error': 'Instagram API не настроен'}
    
    try:
        # Получаем входящие сообщения
        url = f"https://graph.facebook.com/v18.0/{business_account_id}/conversations"
        params = {
            'access_token': access_token,
            'fields': 'participants,messages{from,message,created_time}'
        }
        
        response = requests.get(url, params=params)
        
        if response.status_code != 200:
            return {'success': False, 'error': f'Ошибка API: {response.status_code}'}
        
        data = response.json()
        
        if 'data' not in data:
            return {'success': False, 'error': 'Нет данных от Instagram API'}
        
        new_leads = 0
        
        for conversation in data['data']:
            if 'messages' in conversation and 'data' in conversation['messages']:
                for message in conversation['messages']['data']:
                    # Проверяем, что это входящее сообщение
                    if 'from' in message and message['from'].get('id') != business_account_id:
                        instagram_username = message['from'].get('username', 'unknown')
                        message_text = message.get('message', '')
                        created_time = message.get('created_time', '')
                        
                        # Проверяем, не обрабатывали ли мы уже это сообщение
                        existing_lead = InstagramLead.objects.filter(
                            instagram_username=instagram_username,
                            message=message_text,
                            received_at__date=datetime.fromisoformat(created_time.replace('Z', '+00:00')).date()
                        ).first()
                        
                        if not existing_lead:
                            InstagramLead.objects.create(
                                instagram_username=instagram_username,
                                message=message_text,
                                received_at=datetime.fromisoformat(created_time.replace('Z', '+00:00'))
                            )
                            new_leads += 1
        
        return {
            'success': True,
            'new_leads': new_leads
        }
        
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }


def convert_to_usd(amount, from_currency='RUB'):
    """
    Конвертация суммы в доллары США (упрощенная версия)
    """
    try:
        if from_currency == 'USD':
            return amount
        
        # Фиксированные курсы для простоты (можно обновлять вручную)
        rates = {
            'RUB': 0.011,  # 1 RUB = 0.011 USD (примерно 90 RUB за 1 USD)
            'EUR': 1.08,   # 1 EUR = 1.08 USD
            'UZS': 0.00008 # 1 UZS = 0.00008 USD (примерно 12500 UZS за 1 USD)
        }
        
        rate = rates.get(from_currency, 1.0)
        return Decimal(str(amount)) * Decimal(str(rate))
            
    except Exception as e:
        logger.error(f"Ошибка конвертации валют: {e}")
        return amount


def format_currency(amount, currency='RUB'):
    """
    Форматирование суммы с символом валюты
    """
    currency_symbols = {
        'RUB': '₽',
        'UZS': 'сум',
        'USD': '$',
        'EUR': '€'
    }
    
    symbol = currency_symbols.get(currency, currency)
    
    if currency == 'UZS':
        # Для узбекских сумов убираем дробную часть
        return f"{int(amount):,} {symbol}"
    else:
        return f"{amount:,.2f} {symbol}"

