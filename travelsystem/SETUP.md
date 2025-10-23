# Инструкция по установке и запуску CRM системы

## Быстрый старт

### 1. Установка зависимостей

```bash
# Создание виртуального окружения
python -m venv venv

# Активация виртуального окружения
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Установка зависимостей
pip install -r requirements.txt
```

### 2. Настройка базы данных

```bash
# Создание файла .env
copy env.example .env

# Редактирование .env файла (укажите свои настройки)
# SECRET_KEY=your-secret-key-here
# DEBUG=True
# DB_NAME=travelsystem
# DB_USER=postgres
# DB_PASSWORD=password
# DB_HOST=localhost
# DB_PORT=5432
```

### 3. Создание базы данных PostgreSQL

```sql
CREATE DATABASE travelsystem;
```

### 4. Миграции и создание пользователей

```bash
# Выполнение миграций
python manage.py makemigrations
python manage.py migrate

# Создание пользователей с ролями
python manage.py create_users

# Создание тестовых данных (опционально)
python manage.py create_test_data
```

### 5. Запуск системы

#### Windows:
```bash
# Запуск всех сервисов одной командой
start_services.bat

# Или запуск по отдельности:
# 1. Redis (в отдельном терминале)
redis-server

# 2. Celery worker (в отдельном терминале)
celery -A travelsystem worker -l info

# 3. Celery beat (в отдельном терминале)
celery -A travelsystem beat -l info

# 4. Django сервер (в отдельном терминале)
python manage.py runserver
```

#### Linux/Mac:
```bash
# Запуск всех сервисов одной командой
./start_services.sh

# Или запуск по отдельности (каждый в отдельном терминале):
redis-server
celery -A travelsystem worker -l info
celery -A travelsystem beat -l info
python manage.py runserver
```

### 6. Доступ к системе

Откройте браузер и перейдите по адресу: http://localhost:8000

**Учетные данные:**
- Менеджер: `manager` / `manager123`
- Директор: `director` / `director123`

## Настройка Instagram API

1. Создайте Facebook App в [Facebook Developers](https://developers.facebook.com/)
2. Добавьте Instagram Basic Display API
3. Получите Access Token для Instagram Business Account
4. Укажите в `.env` файле:
   ```
   INSTAGRAM_ACCESS_TOKEN=your-instagram-access-token
   INSTAGRAM_BUSINESS_ACCOUNT_ID=your-business-account-id
   ```

## Структура проекта

```
travelsystem/
├── crm/                    # Основное приложение
├── templates/             # HTML шаблоны
├── static/               # Статические файлы
├── travelsystem/         # Настройки проекта
├── requirements.txt      # Зависимости
├── env.example          # Пример настроек
├── README.md            # Документация
└── SETUP.md             # Инструкция по установке
```

## Возможные проблемы

### Ошибка подключения к PostgreSQL
- Убедитесь, что PostgreSQL запущен
- Проверьте настройки в `.env` файле
- Создайте базу данных `travelsystem`

### Ошибка подключения к Redis
- Убедитесь, что Redis запущен
- Проверьте настройки в `.env` файле

### Ошибки миграций
```bash
python manage.py makemigrations crm
python manage.py migrate
```

### Проблемы с Instagram API
- Проверьте правильность токена доступа
- Убедитесь, что аккаунт является Business Account
- Проверьте права доступа в Facebook App

## Команды управления

```bash
# Создание суперпользователя
python manage.py createsuperuser

# Создание пользователей с ролями
python manage.py create_users

# Создание тестовых данных
python manage.py create_test_data

# Сбор статических файлов
python manage.py collectstatic

# Запуск в режиме разработки
python manage.py runserver 0.0.0.0:8000
```

## Мониторинг

- Django Admin: http://localhost:8000/admin/
- Celery Flower (если установлен): http://localhost:5555
- Redis CLI: `redis-cli`

## Логи

Логи Celery можно посмотреть в консоли или настроить файловое логирование в `settings.py`.

