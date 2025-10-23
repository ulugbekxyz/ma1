from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from crm.models import UserProfile


class Command(BaseCommand):
    help = 'Создает пользователей с ролями для CRM системы'

    def add_arguments(self, parser):
        parser.add_argument(
            '--reset',
            action='store_true',
            help='Удалить существующих пользователей перед созданием новых',
        )

    def handle(self, *args, **options):
        if options['reset']:
            self.stdout.write('Удаление существующих пользователей...')
            User.objects.filter(username__in=['manager', 'director']).delete()
            self.stdout.write(self.style.SUCCESS('Пользователи удалены'))

        # Создание менеджера
        manager, created = User.objects.get_or_create(
            username='manager',
            defaults={
                'email': 'manager@example.com',
                'first_name': 'Менеджер',
                'last_name': 'Системы'
            }
        )
        if created:
            manager.set_password('manager123')
            manager.save()
            self.stdout.write(self.style.SUCCESS('Менеджер создан'))
        else:
            self.stdout.write(self.style.WARNING('Менеджер уже существует'))

        # Создание профиля менеджера
        manager_profile, created = UserProfile.objects.get_or_create(
            user=manager,
            defaults={'role': 'manager'}
        )
        if created:
            self.stdout.write(self.style.SUCCESS('Профиль менеджера создан'))

        # Создание директора
        director, created = User.objects.get_or_create(
            username='director',
            defaults={
                'email': 'director@example.com',
                'first_name': 'Директор',
                'last_name': 'Системы'
            }
        )
        if created:
            director.set_password('director123')
            director.save()
            self.stdout.write(self.style.SUCCESS('Директор создан'))
        else:
            self.stdout.write(self.style.WARNING('Директор уже существует'))

        # Создание профиля директора
        director_profile, created = UserProfile.objects.get_or_create(
            user=director,
            defaults={'role': 'director'}
        )
        if created:
            self.stdout.write(self.style.SUCCESS('Профиль директора создан'))

        self.stdout.write(
            self.style.SUCCESS(
                '\nПользователи созданы:\n'
                'Менеджер: manager / manager123\n'
                'Директор: director / director123'
            )
        )

