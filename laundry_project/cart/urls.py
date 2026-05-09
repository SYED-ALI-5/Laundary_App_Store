from django.urls import path
from . import views

app_name = 'cart'

urlpatterns = [
    path('', views.view_cart, name='cart'),
    path('add/<int:service_id>/', views.add_to_cart, name='add_to_cart'),
    path('remove/<int:item_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('update/<int:item_id>/', views.update_quantity, name='update_quantity'),
    path('checkout/', views.checkout, name='checkout'),
    path('payment-form/', views.payment_form, name='payment_form'),
    path('payment-success/', views.payment_success, name='payment_success'),
    path('subscribe/<int:plan_id>/', views.subscribe_plan, name='subscribe_plan'),
    path('subscription-checkout/<int:plan_id>/', views.subscription_checkout, name='subscription_checkout'),
    path('subscription-success/', views.subscription_success, name='subscription_success'),
]
