from django import template
from django.conf import settings
from crm.utils import convert_to_usd, format_currency

register = template.Library()


@register.filter
def convert_to_usd_filter(amount, from_currency='RUB'):
    """
    Конвертирует сумму в доллары США
    """
    try:
        converted_amount = convert_to_usd(amount, from_currency)
        return format_currency(converted_amount, 'USD')
    except:
        return f"{amount} ₽"


@register.filter
def format_price(amount, currency='RUB'):
    """
    Форматирует цену с символом валюты
    """
    return format_currency(amount, currency)


@register.filter
def divide(value, arg):
    """
    Делит значение на аргумент
    """
    try:
        return float(value) / float(arg)
    except (ValueError, ZeroDivisionError):
        return 0


@register.simple_tag
def get_currency_symbol(currency):
    """
    Возвращает символ валюты
    """
    currency_symbols = {
        'RUB': '₽',
        'UZS': 'сум',
        'USD': '$',
        'EUR': '€'
    }
    return currency_symbols.get(currency, currency)
