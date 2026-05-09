from django.urls import path
from . import views

app_name = 'admin'

urlpatterns = [
    path('', views.dashboard_home, name='dashboard_home'),
    path('services/', views.admin_services, name='admin_services'),
    path('services/create/', views.create_service, name='create_service'),
    path('services/<int:service_id>/edit/', views.edit_service, name='edit_service'),
    path('services/<int:service_id>/delete/', views.delete_service, name='delete_service'),
    path('bookings/', views.admin_bookings, name='admin_bookings'),
    path('bookings/<int:booking_id>/update-status/', views.update_booking_status, name='update_booking_status'),
    path('users/', views.admin_users, name='admin_users'),
    path('users/create/', views.create_user, name='create_user'),
    path('users/<int:user_id>/edit/', views.edit_user, name='edit_user'),
    path('users/<int:user_id>/delete/', views.delete_user, name='delete_user'),
    path('plans/', views.admin_plans, name='admin_plans'),
    path('plans/create/', views.create_plan, name='create_plan'),
    path('plans/<int:plan_id>/edit/', views.edit_plan, name='edit_plan'),
    path('plans/<int:plan_id>/delete/', views.delete_plan, name='delete_plan'),
]
