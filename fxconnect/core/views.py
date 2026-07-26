from django.shortcuts import render
from currencies.models import Currency
from company.models import CompanyProfile


def home(request):
    """
    Public homepage: hero + snapshot of current rates + company summary.
    No login required. Market reference rates & converter are wired in
    once the market and converter apps exist (Steps 5 & 6).
    """
    company = CompanyProfile.get_solo()
    currencies = (
        Currency.objects
        .filter(is_active=True, exchange_rate__isnull=False)
        .select_related('exchange_rate')
    )
    context = {
        'company': company,
        'currencies': currencies,
    }
    return render(request, 'core/home.html', context)


def contact(request):
    """Public contact page — pulls details from the CompanyProfile singleton."""
    company = CompanyProfile.get_solo()
    return render(request, 'core/contact.html', {'company': company})