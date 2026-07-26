from django.shortcuts import render
from django.db.models import Q
from .models import Currency


def public_rates(request):
    """
    Public exchange rate table. Supports ?q= search by code or name.
    No login required — read-only.
    """
    query = request.GET.get('q', '').strip()
    currencies = (
        Currency.objects
        .filter(is_active=True, exchange_rate__isnull=False)
        .select_related('exchange_rate')
    )
    if query:
        currencies = currencies.filter(Q(code__icontains=query) | Q(name__icontains=query))

    return render(request, 'currencies/public_rates.html', {
        'currencies': currencies,
        'query': query,
    })