from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.utils import timezone
from datetime import timedelta

from currencies.models import Currency, ExchangeRate, RateHistory
from market.models import MarketRate


@login_required
def dashboard_home(request):
    """
    Staff dashboard landing page. Available to ALL roles (ADMIN/EDITOR/VIEWER)
    — it's read-only stat cards, matching Section 23 of the spec:
    Today's Rates, Market Reference Rates, Recent Rate Updates, Active Currencies.
    """
    active_currencies_count = Currency.objects.filter(is_active=True).count()
    company_rates_count = ExchangeRate.objects.count()
    market_rates_count = MarketRate.objects.count()

    recent_updates = (
        RateHistory.objects
        .select_related('currency', 'changed_by')
        .order_by('-changed_at')[:8]
    )

    context = {
        'active_currencies_count': active_currencies_count,
        'company_rates_count': company_rates_count,
        'market_rates_count': market_rates_count,
        'recent_updates': recent_updates,
    }
    return render(request, 'dashboard/home.html', context)















# from django.shortcuts import render, redirect, get_object_or_404
# from django.contrib import messages
# from django.contrib.auth import get_user_model

# from accounts.decorators import admin_required, editor_required, any_staff_required
# from accounts.forms import StaffUserForm
# from currencies.models import Currency, ExchangeRate, RateHistory
# from currencies.forms import ExchangeRateForm, CurrencyForm
# from company.models import CompanyProfile
# from company.forms import CompanyProfileForm
# from market.models import MarketRate

# User = get_user_model()


# @any_staff_required
# def dashboard_home(request):
#     """Landing page — summary cards, visible to all staff roles (read-only)."""
#     context = {
#         'total_currencies': Currency.objects.filter(is_active=True).count(),
#         'total_rates': ExchangeRate.objects.count(),
#         'recent_changes': RateHistory.objects.select_related('currency', 'changed_by')[:5],
#         'company': CompanyProfile.get_solo(),
#     }
#     return render(request, 'dashboard/home.html', context)


# # ---------- Exchange Rates ----------

# @any_staff_required
# def rate_list(request):
#     rates = ExchangeRate.objects.select_related('currency', 'updated_by')
#     return render(request, 'dashboard/rates/rate_list.html', {'rates': rates})


# @editor_required
# def rate_add(request):
#     if request.method == 'POST':
#         form = ExchangeRateForm(request.POST)
#         if form.is_valid():
#             rate = form.save(commit=False)
#             rate.updated_by = request.user  # signal reads this for correct history attribution
#             rate.save()
#             messages.success(request, f"Exchange rate for {rate.currency.code} added.")
#             return redirect('dashboard:rate_list')
#     else:
#         form = ExchangeRateForm()
#     return render(request, 'dashboard/rates/rate_form.html', {'form': form, 'title': 'Add Exchange Rate'})


# @editor_required
# def rate_edit(request, id):
#     rate = get_object_or_404(ExchangeRate, id=id)
#     if request.method == 'POST':
#         form = ExchangeRateForm(request.POST, instance=rate)
#         if form.is_valid():
#             updated_rate = form.save(commit=False)
#             updated_rate.updated_by = request.user
#             updated_rate.save()
#             messages.success(request, f"Exchange rate for {rate.currency.code} updated.")
#             return redirect('dashboard:rate_list')
#     else:
#         form = ExchangeRateForm(instance=rate)
#     return render(request, 'dashboard/rates/rate_form.html', {'form': form, 'title': f'Edit {rate.currency.code} Rate'})


# @admin_required
# def rate_delete(request, id):
#     """Deletion is Admin-only — matches your Editor role table (no delete permission)."""
#     rate = get_object_or_404(ExchangeRate, id=id)
#     if request.method == 'POST':
#         code = rate.currency.code
#         rate.delete()
#         messages.success(request, f"Exchange rate for {code} deleted.")
#         return redirect('dashboard:rate_list')
#     return render(request, 'dashboard/rates/rate_confirm_delete.html', {'rate': rate})


# # ---------- Rate History ----------

# @any_staff_required
# def rate_history(request):
#     history = RateHistory.objects.select_related('currency', 'changed_by')[:100]
#     return render(request, 'dashboard/rates/rate_history.html', {'history': history})


# # ---------- Market Rates (view-only here; editing via /admin/ per Step 5) ----------

# @any_staff_required
# def dashboard_market_rates(request):
#     rates = MarketRate.objects.select_related('currency')
#     return render(request, 'dashboard/market/market_rates.html', {'rates': rates})


# # ---------- Currencies ----------

# @editor_required
# def currency_list(request):
#     currencies = Currency.objects.all()
#     return render(request, 'dashboard/currencies/currency_list.html', {'currencies': currencies})


# @editor_required
# def currency_add(request):
#     if request.method == 'POST':
#         form = CurrencyForm(request.POST)
#         if form.is_valid():
#             currency = form.save(commit=False)
#             currency.code = currency.code.upper()
#             currency.save()
#             messages.success(request, f"Currency {currency.code} added.")
#             return redirect('dashboard:currency_list')
#     else:
#         form = CurrencyForm()
#     return render(request, 'dashboard/currencies/currency_form.html', {'form': form, 'title': 'Add Currency'})


# @editor_required
# def currency_edit(request, id):
#     currency = get_object_or_404(Currency, id=id)
#     if request.method == 'POST':
#         form = CurrencyForm(request.POST, instance=currency)
#         if form.is_valid():
#             form.save()
#             messages.success(request, f"Currency {currency.code} updated.")
#             return redirect('dashboard:currency_list')
#     else:
#         form = CurrencyForm(instance=currency)
#     return render(request, 'dashboard/currencies/currency_form.html', {'form': form, 'title': f'Edit {currency.code}'})


# # ---------- Staff Management (Admin only) ----------

# @admin_required
# def staff_list(request):
#     staff = User.objects.all().order_by('username')
#     return render(request, 'dashboard/staff/staff_list.html', {'staff': staff})


# @admin_required
# def staff_add(request):
#     if request.method == 'POST':
#         form = StaffUserForm(request.POST)
#         if form.is_valid():
#             form.save()
#             messages.success(request, "Staff account created.")
#             return redirect('dashboard:staff_list')
#     else:
#         form = StaffUserForm()
#     return render(request, 'dashboard/staff/staff_form.html', {'form': form, 'title': 'Add Staff Member'})


# @admin_required
# def staff_edit(request, id):
#     staff_user = get_object_or_404(User, id=id)
#     if request.method == 'POST':
#         form = StaffUserForm(request.POST, instance=staff_user)
#         if form.is_valid():
#             form.save()
#             messages.success(request, f"{staff_user.username}'s account updated.")
#             return redirect('dashboard:staff_list')
#     else:
#         form = StaffUserForm(instance=staff_user)
#     return render(request, 'dashboard/staff/staff_form.html', {'form': form, 'title': f'Edit {staff_user.username}'})


# # ---------- Company Settings (Admin only) ----------

# @admin_required
# def company_settings(request):
#     company = CompanyProfile.get_solo()
#     if request.method == 'POST':
#         form = CompanyProfileForm(request.POST, request.FILES, instance=company)
#         if form.is_valid():
#             form.save()
#             messages.success(request, "Company information updated.")
#             return redirect('dashboard:company_settings')
#     else:
#         form = CompanyProfileForm(instance=company)
#     return render(request, 'dashboard/company/company_settings.html', {'form': form})