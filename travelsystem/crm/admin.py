from django.contrib import admin
from .models import UserProfile, Client, Tour, Sale, InstagramLead, ExcelUpload


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'role', 'created_at']
    list_filter = ['role', 'created_at']
    search_fields = ['user__username', 'user__email']


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ['name', 'phone', 'email', 'created_at', 'get_interactions_count']
    list_filter = ['created_at']
    search_fields = ['name', 'phone', 'email']
    readonly_fields = ['created_at', 'interactions']


@admin.register(Tour)
class TourAdmin(admin.ModelAdmin):
    list_display = ['name', 'price', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name']


@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    list_display = ['tour', 'client', 'price', 'sale_date', 'manager']
    list_filter = ['sale_date', 'manager']
    search_fields = ['tour__name', 'client__name', 'client__phone']
    date_hierarchy = 'sale_date'


@admin.register(InstagramLead)
class InstagramLeadAdmin(admin.ModelAdmin):
    list_display = ['instagram_username', 'received_at', 'processed', 'client']
    list_filter = ['processed', 'received_at']
    search_fields = ['instagram_username', 'message']


@admin.register(ExcelUpload)
class ExcelUploadAdmin(admin.ModelAdmin):
    list_display = ['file_name', 'uploaded_by', 'uploaded_at', 'clients_added', 'clients_skipped']
    list_filter = ['uploaded_at', 'uploaded_by']
    readonly_fields = ['uploaded_at', 'clients_added', 'clients_skipped', 'errors']

