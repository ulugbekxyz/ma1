@echo off
echo Запуск CRM системы...

echo.
echo 1. Запуск Redis сервера...
start "Redis" cmd /k "redis-server"

echo.
echo 2. Запуск Celery worker...
start "Celery Worker" cmd /k "celery -A travelsystem worker -l info"

echo.
echo 3. Запуск Celery beat...
start "Celery Beat" cmd /k "celery -A travelsystem beat -l info"

echo.
echo 4. Запуск Django сервера...
start "Django Server" cmd /k "python manage.py runserver"

echo.
echo Все сервисы запущены!
echo Django сервер: http://localhost:8000
echo.
pause
