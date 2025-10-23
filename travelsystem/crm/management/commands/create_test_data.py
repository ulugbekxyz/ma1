from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from crm.models import Client, Tour, Sale, UserProfile
from decimal import Decimal
from datetime import datetime, timedelta
import random


class Command(BaseCommand):
    help = 'Создает тестовые данные для CRM системы'

    def add_arguments(self, parser):
        parser.add_argument(
            '--reset',
            action='store_true',
            help='Удалить существующие данные перед созданием новых',
        )

    def handle(self, *args, **options):
        if options['reset']:
            self.stdout.write('Удаление существующих данных...')
            Sale.objects.all().delete()
            Client.objects.all().delete()
            Tour.objects.all().delete()
            self.stdout.write(self.style.SUCCESS('Данные удалены'))

        # Создание туров
        tours_data = [
            {'name': 'Турция - Анталья', 'price': 45000, 'description': 'Отдых на берегу Средиземного моря'},
            {'name': 'Египет - Хургада', 'price': 35000, 'description': 'Красное море, дайвинг, экскурсии'},
            {'name': 'Тайланд - Пхукет', 'price': 65000, 'description': 'Тропический рай, экзотическая кухня'},
            {'name': 'ОАЭ - Дубай', 'price': 55000, 'description': 'Современный мегаполис, шопинг'},
            {'name': 'Испания - Барселона', 'price': 40000, 'description': 'Культурная столица, архитектура Гауди'},
            {'name': 'Греция - Крит', 'price': 38000, 'description': 'Исторические места, критская кухня'},
            {'name': 'Мальдивы - Мале', 'price': 85000, 'description': 'Райские острова, дайвинг'},
            {'name': 'Италия - Рим', 'price': 42000, 'description': 'Вечный город, история, искусство'},
        ]

        tours = []
        for tour_data in tours_data:
            tour, created = Tour.objects.get_or_create(
                name=tour_data['name'],
                defaults={
                    'price': tour_data['price'],
                    'description': tour_data['description'],
                    'is_active': True
                }
            )
            tours.append(tour)
            if created:
                self.stdout.write(f'Тур создан: {tour.name}')

        # Создание клиентов
        clients_data = [
            {'name': 'Иванов Иван Иванович', 'phone': '+7-900-123-45-67', 'email': 'ivanov@example.com'},
            {'name': 'Петрова Анна Сергеевна', 'phone': '+7-900-234-56-78', 'email': 'petrova@example.com'},
            {'name': 'Сидоров Петр Николаевич', 'phone': '+7-900-345-67-89', 'email': 'sidorov@example.com'},
            {'name': 'Козлова Мария Владимировна', 'phone': '+7-900-456-78-90', 'email': 'kozlova@example.com'},
            {'name': 'Морозов Алексей Дмитриевич', 'phone': '+7-900-567-89-01', 'email': 'morozov@example.com'},
            {'name': 'Волкова Елена Александровна', 'phone': '+7-900-678-90-12', 'email': 'volkova@example.com'},
            {'name': 'Новиков Дмитрий Игоревич', 'phone': '+7-900-789-01-23', 'email': 'novikov@example.com'},
            {'name': 'Смирнова Ольга Петровна', 'phone': '+7-900-890-12-34', 'email': 'smirnova@example.com'},
            {'name': 'Кузнецов Андрей Сергеевич', 'phone': '+7-900-901-23-45', 'email': 'kuznetsov@example.com'},
            {'name': 'Попова Наталья Викторовна', 'phone': '+7-900-012-34-56', 'email': 'popova@example.com'},
        ]

        clients = []
        for client_data in clients_data:
            client, created = Client.objects.get_or_create(
                phone=client_data['phone'],
                defaults={
                    'name': client_data['name'],
                    'email': client_data['email']
                }
            )
            clients.append(client)
            if created:
                self.stdout.write(f'Клиент создан: {client.name}')

        # Получаем менеджера
        try:
            manager = User.objects.get(username='manager')
        except User.DoesNotExist:
            self.stdout.write(self.style.ERROR('Пользователь manager не найден. Сначала создайте пользователей.'))
            return

        # Создание продаж
        sales_count = 0
        for i in range(20):  # Создаем 20 продаж
            client = random.choice(clients)
            tour = random.choice(tours)
            
            # Случайная дата в последние 6 месяцев
            days_ago = random.randint(1, 180)
            sale_date = datetime.now() - timedelta(days=days_ago)
            
            # Случайная цена (от 80% до 120% от базовой цены тура)
            price_multiplier = random.uniform(0.8, 1.2)
            sale_price = tour.price * Decimal(str(price_multiplier))
            
            sale = Sale.objects.create(
                tour=tour,
                client=client,
                price=sale_price,
                sale_date=sale_date,
                manager=manager,
                notes=f'Продажа #{i+1}'
            )
            sales_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'\nТестовые данные созданы:\n'
                f'Туров: {len(tours)}\n'
                f'Клиентов: {len(clients)}\n'
                f'Продаж: {sales_count}'
            )
        )

