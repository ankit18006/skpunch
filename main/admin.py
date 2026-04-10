from django.contrib import admin
from .models import PunchOrder, ContactMessage


@admin.register(PunchOrder)
class PunchOrderAdmin(admin.ModelAdmin):
    list_display = ['order_number', 'client_name', 'user', 'status', 'quantity', 'price', 'created_at']
    list_filter = ['status', 'paper_type']
    search_fields = ['order_number', 'client_name', 'user__username']


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'subject', 'is_read', 'created_at']
    list_filter = ['is_read']
