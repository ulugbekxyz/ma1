# CRM Система для продажи туров

CRM-система для автоматизации продаж туристических туров с интеграцией Instagram и загрузкой лидов из Excel.

## Функциональность

### Роли пользователей

#### Менеджер
- Создание и редактирование карточек клиентов
- Добавление продаж туров
- Просмотр списка клиентов и их данных
- Загрузка лидов из Excel файлов
- Обработка лидов из Instagram

#### Директор
- Просмотр аналитики и отчетов
- Общая прибыль от продаж
- Количество новых клиентов (за последние 30 дней)
- Количество постоянных клиентов (с повторными покупками)
- Детальная аналитика по продажам

### Интеграции

#### Instagram Graph API
- Автоматический сбор лидов из Instagram DM
- Периодическая проверка каждые 30 минут
- Создание клиентов на основе Instagram сообщений

#### Загрузка Excel
- Поддержка форматов .xlsx и .xls
- Обязательные колонки: name, phone
- Опциональная колонка: email
- Проверка существующих клиентов
- Автоматическое добавление новых клиентов

## Установка и настройка

### Требования
- Python 3.8+
- MySQL 5.7+ или MariaDB 10.3+
- Redis
- Instagram Business Account

### Установка

1. Клонируйте репозиторий:
```bash
git clone <repository-url>
cd travelsystem
```

2. Создайте виртуальное окружение:
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# или
venv\Scripts\activate  # Windows
```

3. Установите зависимости:
```bash
pip install -r requirements.txt
```

4. Скопируйте файл настроек:
```bash
cp env.example .env
```

5. Настройте переменные окружения в файле `.env`:
```env
SECRET_KEY=your-secret-key-here
DEBUG=True

# Database settings (MySQL)
DB_NAME=travelsystem
DB_USER=root
DB_PASSWORD=password
DB_HOST=localhost
DB_PORT=3306

# Celery settings
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0

# Instagram API settings
INSTAGRAM_ACCESS_TOKEN=your-instagram-access-token
INSTAGRAM_BUSINESS_ACCOUNT_ID=your-business-account-id
```

6. Создайте базу данных MySQL:
```sql
CREATE DATABASE travelsystem CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

7. Выполните миграции:
```bash
python manage.py makemigrations
python manage.py migrate
```

8. Создайте суперпользователя:
```bash
python manage.py createsuperuser
```

9. Создайте профили пользователей с ролями через Django Admin или используйте команду:
```bash
python manage.py shell
```

```python
from django.contrib.auth.models import User
from crm.models import UserProfile

# Создание менеджера
user = User.objects.create_user('manager', 'manager@example.com', 'password')
UserProfile.objects.create(user=user, role='manager')

# Создание директора
user = User.objects.create_user('director', 'director@example.com', 'password')
UserProfile.objects.create(user=user, role='director')
```

### Настройка Instagram API

1. Создайте Facebook App в [Facebook Developers](https://developers.facebook.com/)
2. Добавьте Instagram Basic Display API
3. Получите Access Token для Instagram Business Account
4. Укажите токен и ID бизнес-аккаунта в `.env` файле

### Запуск

1. Запустите Redis сервер:
```bash
redis-server
```

2. Запустите Celery worker:
```bash
celery -A travelsystem worker -l info
```

3. Запустите Celery beat (для периодических задач):
```bash
celery -A travelsystem beat -l info
```

4. Запустите Django сервер:
```bash
python manage.py runserver
```

## Использование

### Вход в систему
- Откройте http://localhost:8000
- Войдите используя созданные учетные данные

### Менеджер
- **Клиенты**: Создание, редактирование, просмотр клиентов
- **Продажи**: Добавление новых продаж туров
- **Excel загрузка**: Загрузка лидов из Excel файлов
- **Instagram лиды**: Обработка лидов из Instagram

### Директор
- **Аналитика**: Просмотр статистики и отчетов
- **Дашборд**: Общие показатели системы

## Структура проекта

```
travelsystem/
├── crm/                    # Основное приложение
│   ├── models.py          # Модели данных
│   ├── views.py           # Представления
│   ├── forms.py           # Формы
│   ├── urls.py            # URL маршруты
│   ├── admin.py           # Админ панель
│   ├── tasks.py           # Celery задачи
│   └── utils.py           # Утилиты
├── templates/             # HTML шаблоны
│   └── crm/
├── static/               # Статические файлы
├── media/                # Загруженные файлы
├── travelsystem/         # Настройки проекта
│   ├── settings.py
│   ├── urls.py
│   └── celery.py
└── requirements.txt      # Зависимости
```

## API Instagram

Система использует Instagram Graph API для получения входящих сообщений. Настройте следующие параметры:

- `INSTAGRAM_ACCESS_TOKEN` - токен доступа к Instagram API
- `INSTAGRAM_BUSINESS_ACCOUNT_ID` - ID бизнес-аккаунта Instagram

## Периодические задачи

- **Получение лидов из Instagram**: каждые 30 минут
- **Очистка старых лидов**: каждый день в 2:00

## Технологии

- **Backend**: Django 4.2, MySQL
- **Frontend**: Bootstrap 5, HTML/CSS/JavaScript
- **Задачи**: Celery, Redis
- **API**: Instagram Graph API
- **Файлы**: openpyxl, xlrd

## Лицензия

MIT License
