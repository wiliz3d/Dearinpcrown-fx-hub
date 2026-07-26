from django.shortcuts import render
from .models import CompanyProfile


def company_info(request):
    """Public company info page — no login required."""
    company = CompanyProfile.get_solo()
    return render(request, 'company/company_info.html', {'company': company})