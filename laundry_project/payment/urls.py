from django.urls import path
from . import views

app_name = 'payment'

urlpatterns = [
    path('history/', views.payment_history, name='history'),
]
