from django.urls import path
from . import views

app_name = 'converter'

urlpatterns = [
    path('converter/', views.public_converter, name='public_converter'),
]