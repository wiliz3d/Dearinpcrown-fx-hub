from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.dashboard_home, name='home'),

    path('rates/', views.rate_list, name='rate_list'),
    path('rates/add/', views.rate_add, name='rate_add'),
    path('rates/edit/<uuid:id>/', views.rate_edit, name='rate_edit'),
    path('rates/delete/<uuid:id>/', views.rate_delete, name='rate_delete'),

    path('rate-history/', views.rate_history, name='rate_history'),
    path('market-rates/', views.dashboard_market_rates, name='market_rates'),

    path('currencies/', views.currency_list, name='currency_list'),
    path('currencies/add/', views.currency_add, name='currency_add'),
    path('currencies/edit/<int:id>/', views.currency_edit, name='currency_edit'),

    path('staff/', views.staff_list, name='staff_list'),
    path('staff/add/', views.staff_add, name='staff_add'),
    path('staff/edit/<int:id>/', views.staff_edit, name='staff_edit'),

    path('company/', views.company_settings, name='company_settings'),
]