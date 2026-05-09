from django.contrib import admin
from .models import Booking

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('id', 'full_name', 'service', 'pickup_date', 'status', 'created_at')
    list_filter = ('status', 'pickup_date', 'service')
    search_fields = ('full_name', 'email', 'phone', 'id')
    readonly_fields = ('created_at',)
