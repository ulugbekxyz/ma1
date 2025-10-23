from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from crm.models import UserProfile


class Command(BaseCommand):
    help = 'Показывает всех пользователей системы'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Пользователи системы:'))
        self.stdout.write('')
        
        for user in User.objects.all():
            try:
                profile = user.userprofile
                role = profile.get_role_display()
            except UserProfile.DoesNotExist:
                role = 'Без роли'
            
            self.stdout.write(f'Логин: {user.username}')
            self.stdout.write(f'Имя: {user.first_name} {user.last_name}')
            self.stdout.write(f'Email: {user.email}')
            self.stdout.write(f'Роль: {role}')
            self.stdout.write(f'Активен: {"Да" if user.is_active else "Нет"}')
            self.stdout.write('-' * 40)
