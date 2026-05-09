# booking/urls.py
from django.urls import path
from . import views

app_name = 'booking'

urlpatterns = [
    path('', views.booking_view, name='booking'),
    path('confirmation/<int:booking_id>/', views.booking_confirmation, name='booking_confirmation'),
    path('tracking/<int:booking_id>/', views.order_tracking, name='order_tracking'),
    path('history/', views.booking_history, name='booking_history'),
]
