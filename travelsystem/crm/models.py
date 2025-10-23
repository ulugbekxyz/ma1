from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
import json


class UserProfile(models.Model):
    """Профиль пользователя с ролью"""
    ROLE_CHOICES = [
        ('employee', 'Сотрудник'),
        ('manager', 'Менеджер'),
        ('director', 'Директор'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.user.username} ({self.get_role_display()})"


class Client(models.Model):
    """Модель клиента"""
    name = models.CharField(max_length=200, verbose_name="Имя")
    email = models.EmailField(blank=True, null=True, verbose_name="Email")
    phone = models.CharField(max_length=20, verbose_name="Телефон")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    interactions = models.JSONField(default=list, blank=True, verbose_name="История взаимодействий")
    instagram_username = models.CharField(max_length=100, blank=True, null=True, verbose_name="Instagram")
    
    class Meta:
        verbose_name = "Клиент"
        verbose_name_plural = "Клиенты"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} ({self.phone})"
    
    def add_interaction(self, interaction_type, content, created_by=None):
        """Добавить взаимодействие с клиентом"""
        interaction = {
            'type': interaction_type,
            'content': content,
            'date': timezone.now().isoformat(),
            'created_by': created_by.username if created_by else 'Система'
        }
        self.interactions.append(interaction)
        self.save()
    
    def get_interactions_count(self):
        """Получить количество взаимодействий"""
        return len(self.interactions)


class Tour(models.Model):
    """Модель тура"""
    CURRENCY_CHOICES = [
        ('RUB', 'Рубль (₽)'),
        ('UZS', 'Узбекский сум'),
        ('USD', 'Доллар ($)'),
        ('EUR', 'Евро (€)'),
    ]
    
    name = models.CharField(max_length=200, verbose_name="Название тура")
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Цена")
    currency = models.CharField(max_length=3, choices=CURRENCY_CHOICES, default='RUB', verbose_name="Валюта")
    description = models.TextField(blank=True, verbose_name="Описание")
    is_active = models.BooleanField(default=True, verbose_name="Активен")
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Тур"
        verbose_name_plural = "Туры"
        ordering = ['name']
    
    def __str__(self):
        from .utils import format_currency
        return f"{self.name} - {format_currency(self.price, self.currency)}"


class Sale(models.Model):
    """Модель продажи"""
    CURRENCY_CHOICES = [
        ('RUB', 'Рубль (₽)'),
        ('UZS', 'Узбекский сум'),
        ('USD', 'Доллар ($)'),
        ('EUR', 'Евро (€)'),
    ]
    
    tour = models.ForeignKey(Tour, on_delete=models.CASCADE, verbose_name="Тур")
    client = models.ForeignKey(Client, on_delete=models.CASCADE, verbose_name="Клиент")
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Цена продажи")
    currency = models.CharField(max_length=3, choices=CURRENCY_CHOICES, default='RUB', verbose_name="Валюта")
    sale_date = models.DateTimeField(default=timezone.now, verbose_name="Дата продажи")
    manager = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Менеджер")
    notes = models.TextField(blank=True, verbose_name="Примечания")
    
    class Meta:
        verbose_name = "Продажа"
        verbose_name_plural = "Продажи"
        ordering = ['-sale_date']
    
    def __str__(self):
        return f"{self.tour.name} - {self.client.name} ({self.sale_date.strftime('%d.%m.%Y')})"
    
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # Добавляем взаимодействие о продаже
        from .utils import format_currency
        self.client.add_interaction(
            'sale',
            f"Продажа тура '{self.tour.name}' на сумму {format_currency(self.price, self.currency)}",
            self.manager
        )


class InstagramLead(models.Model):
    """Модель для хранения лидов из Instagram"""
    instagram_username = models.CharField(max_length=100, verbose_name="Instagram пользователь")
    message = models.TextField(verbose_name="Сообщение")
    received_at = models.DateTimeField(auto_now_add=True, verbose_name="Получено")
    processed = models.BooleanField(default=False, verbose_name="Обработано")
    client = models.ForeignKey(Client, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Клиент")
    
    class Meta:
        verbose_name = "Instagram лид"
        verbose_name_plural = "Instagram лиды"
        ordering = ['-received_at']
    
    def __str__(self):
        return f"@{self.instagram_username} - {self.received_at.strftime('%d.%m.%Y %H:%M')}"


class ExcelUpload(models.Model):
    """Модель для отслеживания загрузок Excel файлов"""
    file_name = models.CharField(max_length=255, verbose_name="Имя файла")
    uploaded_by = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Загружено")
    uploaded_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата загрузки")
    clients_added = models.IntegerField(default=0, verbose_name="Клиентов добавлено")
    clients_skipped = models.IntegerField(default=0, verbose_name="Клиентов пропущено")
    errors = models.JSONField(default=list, blank=True, verbose_name="Ошибки")
    
    class Meta:
        verbose_name = "Загрузка Excel"
        verbose_name_plural = "Загрузки Excel"
        ordering = ['-uploaded_at']
    
    def __str__(self):
        return f"{self.file_name} - {self.uploaded_at.strftime('%d.%m.%Y %H:%M')}"

