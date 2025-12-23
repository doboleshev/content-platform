from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, Post, Subscription


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['phone_number', 'username', 'is_subscribed', 'subscription_expires_at', 'created_at']
    list_filter = ['is_subscribed', 'is_staff', 'is_superuser']
    search_fields = ['phone_number', 'username']
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Дополнительная информация', {'fields': ('phone_number', 'is_subscribed', 'subscription_expires_at')}),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('Дополнительная информация', {'fields': ('phone_number',)}),
    )


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'access_type', 'created_at']
    list_filter = ['access_type', 'created_at']
    search_fields = ['title', 'content']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = ['user', 'amount', 'currency', 'status', 'created_at', 'expires_at']
    list_filter = ['status', 'currency', 'created_at']
    search_fields = ['user__phone_number', 'stripe_payment_intent_id']
    readonly_fields = ['created_at']


