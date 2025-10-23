from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from crm.models import UserProfile


class Command(BaseCommand):
    help = 'Создает аккаунт сотрудника'

    def handle(self, *args, **options):
        # Создаем пользователя сотрудника
        employee_user, created = User.objects.get_or_create(
            username='employee',
            defaults={
                'first_name': 'Мария',
                'last_name': 'Сидорова',
                'email': 'employee@travelsystem.com',
                'is_staff': True,
                'is_active': True
            }
        )

        if created:
            employee_user.set_password('employee123')
            employee_user.save()
            self.stdout.write(
                self.style.SUCCESS('Пользователь сотрудника создан')
            )
        else:
            self.stdout.write('Пользователь сотрудника уже существует')

        # Создаем профиль сотрудника
        employee_profile, created = UserProfile.objects.get_or_create(
            user=employee_user,
            defaults={
                'role': 'employee'
            }
        )

        if created:
            self.stdout.write(
                self.style.SUCCESS('Профиль сотрудника создан')
            )
        else:
            self.stdout.write('Профиль сотрудника уже существует')

        self.stdout.write('')
        self.stdout.write(self.style.WARNING('Данные для входа:'))
        self.stdout.write(f'Логин: {employee_user.username}')
        self.stdout.write(f'Пароль: employee123')
        self.stdout.write(f'Роль: {employee_profile.role}')
        self.stdout.write('')
        self.stdout.write(self.style.SUCCESS('Аккаунт сотрудника готов к использованию!'))
