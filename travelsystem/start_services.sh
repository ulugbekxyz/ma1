#!/bin/bash

echo "Запуск CRM системы..."

echo ""
echo "1. Запуск Redis сервера..."
redis-server &
REDIS_PID=$!

echo ""
echo "2. Запуск Celery worker..."
celery -A travelsystem worker -l info &
CELERY_WORKER_PID=$!

echo ""
echo "3. Запуск Celery beat..."
celery -A travelsystem beat -l info &
CELERY_BEAT_PID=$!

echo ""
echo "4. Запуск Django сервера..."
python manage.py runserver &
DJANGO_PID=$!

echo ""
echo "Все сервисы запущены!"
echo "Django сервер: http://localhost:8000"
echo ""
echo "Для остановки нажмите Ctrl+C"

# Функция для остановки всех процессов
cleanup() {
    echo ""
    echo "Остановка сервисов..."
    kill $REDIS_PID $CELERY_WORKER_PID $CELERY_BEAT_PID $DJANGO_PID 2>/dev/null
    exit 0
}

# Обработка сигнала прерывания
trap cleanup SIGINT SIGTERM

# Ожидание
wait

