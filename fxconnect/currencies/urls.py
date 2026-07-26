from django.urls import path
from . import views

app_name = 'currencies'

urlpatterns = [
    path('rates/', views.public_rates, name='public_rates'),
]