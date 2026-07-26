from django.urls import path
from . import views

app_name = 'market'

urlpatterns = [
    path('market-rates/', views.public_market_rates, name='public_market_rates'),
]