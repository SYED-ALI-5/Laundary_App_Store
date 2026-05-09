from django.contrib import admin
from .models import Service, SubscriptionPlan, UserSubscription

@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'price_type', 'base_price', 'unit')
    list_filter = ('category', 'price_type')
    search_fields = ('title', 'description')
    fieldsets = (
        ('Basic Info', {
            'fields': ('title', 'description', 'category', 'image')
        }),
        ('Pricing', {
            'fields': ('price_type', 'base_price', 'min_quantity', 'unit')
        }),
    )


@admin.register(SubscriptionPlan)
class SubscriptionPlanAdmin(admin.ModelAdmin):
    list_display = ('name', 'billing_cycle', 'price', 'bag_limit', 'is_active', 'sort_order')
    list_filter = ('billing_cycle', 'is_active')
    search_fields = ('name', 'features')
    list_editable = ('is_active', 'sort_order')
    fieldsets = (
        ('Basic Info', {
            'fields': ('name', 'billing_cycle', 'price', 'bag_limit')
        }),
        ('Features', {
            'fields': ('features', 'is_active', 'sort_order')
        }),
    )


@admin.register(UserSubscription)
class UserSubscriptionAdmin(admin.ModelAdmin):
    list_display = ('user', 'plan', 'status', 'start_date', 'end_date', 'bags_used', 'bags_remaining')
    list_filter = ('status', 'plan')
    search_fields = ('user__username', 'user__email')
    raw_id_fields = ('user',)
    fieldsets = (
        ('Subscription Details', {
            'fields': ('user', 'plan', 'status', 'start_date', 'end_date')
        }),
        ('Usage', {
            'fields': ('bags_used',)
        }),
    )
