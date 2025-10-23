from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Sum, Count, Q
from django.db.models.functions import TruncMonth
from django.utils import timezone
from datetime import datetime, timedelta
import openpyxl
import xlrd
import json
import logging

logger = logging.getLogger(__name__)
from .models import Client, Tour, Sale, UserProfile, InstagramLead, ExcelUpload
from .forms import LoginForm, ClientForm, TourForm, SaleForm, ExcelUploadForm, UserProfileForm
from .utils import process_excel_file, get_instagram_leads


def login_view(request):
    """Представление для входа в систему"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = LoginForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('dashboard')
    else:
        form = LoginForm()
    
    return render(request, 'crm/login.html', {'form': form})


def logout_view(request):
    """Представление для выхода из системы"""
    logout(request)
    return redirect('login')


@login_required
def dashboard(request):
    """Главная страница (дашборд)"""
    try:
        profile = request.user.userprofile
    except UserProfile.DoesNotExist:
        messages.error(request, 'У вас нет профиля. Обратитесь к администратору.')
        return redirect('login')
    
    if profile.role == 'manager':
        return manager_dashboard(request)
    elif profile.role == 'director':
        return director_dashboard(request)
    else:
        messages.error(request, 'Неизвестная роль пользователя.')
        return redirect('login')


def manager_dashboard(request):
    """Дашборд менеджера"""
    clients = Client.objects.all().order_by('-created_at')[:10]
    recent_sales = Sale.objects.filter(manager=request.user).order_by('-sale_date')[:5]
    tours = Tour.objects.filter(is_active=True)
    
    context = {
        'clients': clients,
        'recent_sales': recent_sales,
        'tours': tours,
        'role': 'manager'
    }
    return render(request, 'crm/manager_dashboard.html', context)


def director_dashboard(request):
    """Дашборд директора"""
    # Общая прибыль
    total_profit = Sale.objects.aggregate(total=Sum('price'))['total'] or 0
    
    # Новые клиенты за последние 30 дней
    thirty_days_ago = timezone.now() - timedelta(days=30)
    new_clients = Client.objects.filter(created_at__gte=thirty_days_ago).count()
    
    # Старые клиенты (с повторными покупками)
    clients_with_multiple_sales = Client.objects.annotate(
        sales_count=Count('sale')
    ).filter(sales_count__gt=1).count()
    
    # Общее количество клиентов
    total_clients = Client.objects.count()
    
    # Продажи за последние 30 дней
    recent_sales = Sale.objects.filter(sale_date__gte=thirty_days_ago)
    recent_profit = recent_sales.aggregate(total=Sum('price'))['total'] or 0
    
    # Топ менеджеры по продажам
    top_managers = User.objects.annotate(
        total_sales=Sum('sale__price')
    ).filter(total_sales__isnull=False).order_by('-total_sales')[:5]
    
    context = {
        'total_profit': total_profit,
        'new_clients': new_clients,
        'old_clients': clients_with_multiple_sales,
        'total_clients': total_clients,
        'recent_profit': recent_profit,
        'top_managers': top_managers,
        'role': 'director'
    }
    return render(request, 'crm/director_dashboard.html', context)


@login_required
def clients_list(request):
    """Список клиентов"""
    search = request.GET.get('search', '')
    clients = Client.objects.all()
    
    if search:
        clients = clients.filter(
            Q(name__icontains=search) | 
            Q(phone__icontains=search) | 
            Q(email__icontains=search)
        )
    
    clients = clients.order_by('-created_at')
    
    context = {
        'clients': clients,
        'search': search
    }
    return render(request, 'crm/clients_list.html', context)


@login_required
def client_detail(request, client_id):
    """Детальная информация о клиенте"""
    client = get_object_or_404(Client, id=client_id)
    sales = Sale.objects.filter(client=client).order_by('-sale_date')
    
    context = {
        'client': client,
        'sales': sales
    }
    return render(request, 'crm/client_detail.html', context)


@login_required
def client_create(request):
    """Создание нового клиента"""
    if request.method == 'POST':
        form = ClientForm(request.POST)
        if form.is_valid():
            client = form.save()
            client.add_interaction('created', 'Клиент создан в системе', request.user)
            messages.success(request, f'Клиент {client.name} успешно создан.')
            return redirect('client_detail', client_id=client.id)
    else:
        form = ClientForm()
    
    return render(request, 'crm/client_form.html', {'form': form, 'title': 'Создать клиента'})


@login_required
def client_edit(request, client_id):
    """Редактирование клиента"""
    client = get_object_or_404(Client, id=client_id)
    
    if request.method == 'POST':
        form = ClientForm(request.POST, instance=client)
        if form.is_valid():
            form.save()
            client.add_interaction('updated', 'Данные клиента обновлены', request.user)
            messages.success(request, 'Клиент успешно обновлен.')
            return redirect('client_detail', client_id=client.id)
    else:
        form = ClientForm(instance=client)
    
    return render(request, 'crm/client_form.html', {
        'form': form, 
        'title': 'Редактировать клиента',
        'client': client
    })


@login_required
def sales_list(request):
    """Список продаж"""
    sales = Sale.objects.all().order_by('-sale_date')
    
    # Фильтрация по менеджеру
    manager_id = request.GET.get('manager')
    if manager_id:
        sales = sales.filter(manager_id=manager_id)
    
    # Фильтрация по дате
    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')
    
    if date_from:
        sales = sales.filter(sale_date__gte=date_from)
    if date_to:
        sales = sales.filter(sale_date__lte=date_to)
    
    context = {
        'sales': sales,
        'managers': User.objects.filter(userprofile__role='manager')
    }
    return render(request, 'crm/sales_list.html', context)


@login_required
def sale_create(request):
    """Создание новой продажи"""
    if request.method == 'POST':
        form = SaleForm(request.POST)
        if form.is_valid():
            sale = form.save(commit=False)
            sale.manager = request.user
            sale.save()
            messages.success(request, 'Продажа успешно создана.')
            return redirect('sales_list')
    else:
        form = SaleForm()
    
    return render(request, 'crm/sale_form.html', {'form': form, 'title': 'Создать продажу'})


@login_required
def excel_upload(request):
    """Загрузка лидов из Excel"""
    if request.method == 'POST':
        form = ExcelUploadForm(request.POST, request.FILES)
        if form.is_valid():
            file = form.cleaned_data['file']
            result = process_excel_file(file, request.user)
            
            if result['success']:
                messages.success(request, f"Успешно добавлено {result['added']} клиентов, пропущено {result['skipped']}")
            else:
                messages.error(request, f"Ошибка при обработке файла: {result['error']}")
            
            return redirect('excel_upload')
    else:
        form = ExcelUploadForm()
    
    # Показываем последние загрузки
    recent_uploads = ExcelUpload.objects.filter(uploaded_by=request.user).order_by('-uploaded_at')[:10]
    
    context = {
        'form': form,
        'recent_uploads': recent_uploads
    }
    return render(request, 'crm/excel_upload.html', context)


@login_required
def instagram_leads(request):
    """Просмотр лидов из Instagram"""
    leads = InstagramLead.objects.all().order_by('-received_at')
    
    context = {
        'leads': leads
    }
    return render(request, 'crm/instagram_leads.html', context)


@login_required
def process_instagram_lead(request, lead_id):
    """Обработка лида из Instagram"""
    lead = get_object_or_404(InstagramLead, id=lead_id)
    
    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'create_client':
            # Создаем клиента
            client = Client.objects.create(
                name=lead.instagram_username,
                instagram_username=lead.instagram_username,
                phone='',  # Телефон не указан
                email=''
            )
            client.add_interaction('instagram_dm', lead.message)
            lead.client = client
            lead.processed = True
            lead.save()
            messages.success(request, f'Клиент {client.name} создан из Instagram лида.')
        
        elif action == 'link_client':
            client_id = request.POST.get('client_id')
            if client_id:
                client = Client.objects.get(id=client_id)
                client.add_interaction('instagram_dm', lead.message)
                lead.client = client
                lead.processed = True
                lead.save()
                messages.success(request, f'Лид привязан к клиенту {client.name}.')
        
        return redirect('instagram_leads')
    
    # Получаем список клиентов для привязки
    clients = Client.objects.all().order_by('name')
    
    context = {
        'lead': lead,
        'clients': clients
    }
    return render(request, 'crm/process_instagram_lead.html', context)


@login_required
def analytics(request):
    """Аналитика (только для директора)"""
    try:
        profile = request.user.userprofile
        if profile.role != 'director':
            messages.error(request, 'У вас нет доступа к этой странице.')
            return redirect('dashboard')
    except UserProfile.DoesNotExist:
        messages.error(request, 'У вас нет профиля.')
        return redirect('login')
    
    # Детальная аналитика
    total_sales = Sale.objects.count()
    total_revenue = Sale.objects.aggregate(total=Sum('price'))['total'] or 0
    avg_sale = total_revenue / total_sales if total_sales > 0 else 0
    
    # Продажи по месяцам (упрощенная версия для быстрой загрузки)
    monthly_sales = []
    try:
        # Получаем только последние 12 месяцев для ускорения
        from datetime import datetime, timedelta
        twelve_months_ago = timezone.now() - timedelta(days=365)
        
        monthly_sales = Sale.objects.filter(
            sale_date__gte=twelve_months_ago
        ).annotate(
            month=TruncMonth('sale_date')
        ).values('month').annotate(
            count=Count('id'),
            revenue=Sum('price')
        ).order_by('month')[:12]  # Ограничиваем до 12 месяцев
    except Exception as e:
        logger.error(f"Ошибка получения месячных продаж: {e}")
        monthly_sales = []
    
    # Топ туры (ограничиваем для быстрой загрузки)
    top_tours = []
    try:
        top_tours = Tour.objects.annotate(
            sales_count=Count('sale'),
            revenue=Sum('sale__price')
        ).filter(sales_count__gt=0).order_by('-sales_count')[:5]  # Только топ-5
    except Exception as e:
        logger.error(f"Ошибка получения топ туров: {e}")
        top_tours = []
    
    context = {
        'total_sales': total_sales,
        'total_revenue': total_revenue,
        'avg_sale': avg_sale,
        'monthly_sales': monthly_sales,
        'top_tours': top_tours
    }
    return render(request, 'crm/analytics.html', context)


@login_required
def tours_list(request):
    """Список туров"""
    try:
        profile = request.user.userprofile
        if profile.role not in ['manager', 'director']:
            messages.error(request, 'У вас нет доступа к этой странице.')
            return redirect('dashboard')
    except UserProfile.DoesNotExist:
        messages.error(request, 'У вас нет профиля.')
        return redirect('login')
    
    tours = Tour.objects.all().order_by('-created_at')
    
    context = {
        'tours': tours,
        'role': profile.role
    }
    return render(request, 'crm/tours_list.html', context)


@login_required
def tour_create(request):
    """Создание нового тура"""
    try:
        profile = request.user.userprofile
        if profile.role not in ['manager', 'director']:
            messages.error(request, 'У вас нет доступа к этой странице.')
            return redirect('dashboard')
    except UserProfile.DoesNotExist:
        messages.error(request, 'У вас нет профиля.')
        return redirect('login')
    
    if request.method == 'POST':
        form = TourForm(request.POST)
        if form.is_valid():
            tour = form.save()
            messages.success(request, f'Тур "{tour.name}" успешно создан!')
            return redirect('tours_list')
    else:
        form = TourForm()
    
    context = {
        'form': form,
        'title': 'Создать тур',
        'role': profile.role
    }
    return render(request, 'crm/tour_form.html', context)


@login_required
def tour_edit(request, tour_id):
    """Редактирование тура"""
    try:
        profile = request.user.userprofile
        if profile.role not in ['manager', 'director']:
            messages.error(request, 'У вас нет доступа к этой странице.')
            return redirect('dashboard')
    except UserProfile.DoesNotExist:
        messages.error(request, 'У вас нет профиля.')
        return redirect('login')
    
    tour = get_object_or_404(Tour, id=tour_id)
    
    if request.method == 'POST':
        form = TourForm(request.POST, instance=tour)
        if form.is_valid():
            tour = form.save()
            messages.success(request, f'Тур "{tour.name}" успешно обновлен!')
            return redirect('tours_list')
    else:
        form = TourForm(instance=tour)
    
    context = {
        'form': form,
        'title': f'Редактировать тур "{tour.name}"',
        'tour': tour,
        'role': profile.role
    }
    return render(request, 'crm/tour_form.html', context)


@login_required
def tour_delete(request, tour_id):
    """Удаление тура"""
    try:
        profile = request.user.userprofile
        if profile.role not in ['manager', 'director']:
            messages.error(request, 'У вас нет доступа к этой странице.')
            return redirect('dashboard')
    except UserProfile.DoesNotExist:
        messages.error(request, 'У вас нет профиля.')
        return redirect('login')
    
    tour = get_object_or_404(Tour, id=tour_id)
    
    # Проверяем, есть ли продажи этого тура
    sales_count = Sale.objects.filter(tour=tour).count()
    if sales_count > 0:
        messages.error(request, f'Нельзя удалить тур "{tour.name}", так как есть {sales_count} продаж этого тура.')
        return redirect('tours_list')
    
    if request.method == 'POST':
        tour_name = tour.name
        tour.delete()
        messages.success(request, f'Тур "{tour_name}" успешно удален!')
        return redirect('tours_list')
    
    context = {
        'tour': tour,
        'role': profile.role
    }
    return render(request, 'crm/tour_confirm_delete.html', context)

