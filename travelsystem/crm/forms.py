from django import forms
from django.contrib.auth.forms import AuthenticationForm
from .models import Client, Tour, Sale, UserProfile
from django.contrib.auth.models import User


class LoginForm(AuthenticationForm):
    """Форма входа"""
    username = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Логин'
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Пароль'
        })
    )


class ClientForm(forms.ModelForm):
    """Форма для создания/редактирования клиента"""
    class Meta:
        model = Client
        fields = ['name', 'email', 'phone', 'instagram_username']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'instagram_username': forms.TextInput(attrs={'class': 'form-control'}),
        }


class TourForm(forms.ModelForm):
    """Форма для создания/редактирования тура"""
    class Meta:
        model = Tour
        fields = ['name', 'price', 'currency', 'description', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'currency': forms.Select(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class SaleForm(forms.ModelForm):
    """Форма для создания продажи"""
    class Meta:
        model = Sale
        fields = ['tour', 'client', 'price', 'currency', 'notes']
        widgets = {
            'tour': forms.Select(attrs={'class': 'form-control'}),
            'client': forms.Select(attrs={'class': 'form-control'}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'currency': forms.Select(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Показываем только активные туры
        self.fields['tour'].queryset = Tour.objects.filter(is_active=True)
        # Показываем только клиентов
        self.fields['client'].queryset = Client.objects.all().order_by('name')


class ExcelUploadForm(forms.Form):
    """Форма для загрузки Excel файла"""
    file = forms.FileField(
        label='Excel файл',
        help_text='Поддерживаемые форматы: .xlsx, .xls',
        widget=forms.FileInput(attrs={
            'class': 'form-control',
            'accept': '.xlsx,.xls'
        })
    )
    
    def clean_file(self):
        file = self.cleaned_data.get('file')
        if file:
            # Проверяем расширение файла
            if not file.name.endswith(('.xlsx', '.xls')):
                raise forms.ValidationError('Файл должен быть в формате Excel (.xlsx или .xls)')
            
            # Проверяем размер файла (максимум 5MB)
            if file.size > 5 * 1024 * 1024:
                raise forms.ValidationError('Размер файла не должен превышать 5MB')
        
        return file


class UserProfileForm(forms.ModelForm):
    """Форма для создания профиля пользователя"""
    username = forms.CharField(max_length=150, widget=forms.TextInput(attrs={'class': 'form-control'}))
    email = forms.EmailField(widget=forms.EmailInput(attrs={'class': 'form-control'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control'}))
    
    class Meta:
        model = UserProfile
        fields = ['role']
        widgets = {
            'role': forms.Select(attrs={'class': 'form-control'})
        }
    
    def save(self, commit=True):
        profile = super().save(commit=False)
        if commit:
            # Создаем пользователя
            user = User.objects.create_user(
                username=self.cleaned_data['username'],
                email=self.cleaned_data['email'],
                password=self.cleaned_data['password']
            )
            profile.user = user
            profile.save()
        return profile

