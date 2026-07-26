from django.shortcuts import render
from currencies.models import Currency
from .services.market_service import get_market_rate


def public_market_rates(request):
    """
    Public market reference rate page. Loops active currencies and asks
    the service layer for each one — the view never talks to the API
    or the DB cache directly, keeping that logic isolated.
    """
    currencies = Currency.objects.filter(is_active=True)
    rates = []
    for currency in currencies:
        data = get_market_rate(currency.code)
        if data:
            rates.append(data)

    return render(request, 'market/public_market_rates.html', {'rates': rates})