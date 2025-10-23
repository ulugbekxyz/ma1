from django.urls import path
from . import views

urlpatterns = [
    # Аутентификация
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    # Главная страница
    path('', views.dashboard, name='dashboard'),
    
    # Клиенты
    path('clients/', views.clients_list, name='clients_list'),
    path('clients/create/', views.client_create, name='client_create'),
    path('clients/<int:client_id>/', views.client_detail, name='client_detail'),
    path('clients/<int:client_id>/edit/', views.client_edit, name='client_edit'),
    
    # Туры
    path('tours/', views.tours_list, name='tours_list'),
    path('tours/create/', views.tour_create, name='tour_create'),
    path('tours/<int:tour_id>/edit/', views.tour_edit, name='tour_edit'),
    path('tours/<int:tour_id>/delete/', views.tour_delete, name='tour_delete'),
    
    # Продажи
    path('sales/', views.sales_list, name='sales_list'),
    path('sales/create/', views.sale_create, name='sale_create'),
    
    # Загрузка Excel
    path('excel-upload/', views.excel_upload, name='excel_upload'),
    
    # Instagram лиды
    path('instagram-leads/', views.instagram_leads, name='instagram_leads'),
    path('instagram-leads/<int:lead_id>/process/', views.process_instagram_lead, name='process_instagram_lead'),
    
    # Аналитика (только для директора)
    path('analytics/', views.analytics, name='analytics'),
]

