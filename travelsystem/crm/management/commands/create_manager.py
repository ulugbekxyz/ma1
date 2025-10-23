from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from crm.models import UserProfile


class Command(BaseCommand):
    help = 'Создает аккаунт менеджера'

    def handle(self, *args, **options):
        # Создаем пользователя менеджера
        manager_user, created = User.objects.get_or_create(
            username='manager',
            defaults={
                'first_name': 'Алексей',
                'last_name': 'Петров',
                'email': 'manager@travelsystem.com',
                'is_staff': True,
                'is_active': True
            }
        )

        if created:
            manager_user.set_password('manager123')
            manager_user.save()
            self.stdout.write(
                self.style.SUCCESS('Пользователь менеджера создан')
            )
        else:
            self.stdout.write('Пользователь менеджера уже существует')

        # Создаем профиль менеджера
        manager_profile, created = UserProfile.objects.get_or_create(
            user=manager_user,
            defaults={
                'role': 'manager'
            }
        )

        if created:
            self.stdout.write(
                self.style.SUCCESS('Профиль менеджера создан')
            )
        else:
            self.stdout.write('Профиль менеджера уже существует')

        self.stdout.write('')
        self.stdout.write(self.style.WARNING('Данные для входа:'))
        self.stdout.write(f'Логин: {manager_user.username}')
        self.stdout.write(f'Пароль: manager123')
        self.stdout.write(f'Роль: {manager_profile.role}')
        self.stdout.write('')
        self.stdout.write(self.style.SUCCESS('Аккаунт менеджера готов к использованию!'))
