from django.contrib import admin
from .models import Member, Subscription

class SubscriptionInline(admin.TabularInline):
    model = Subscription
    extra = 0
    readonly_fields = ['start_date', 'end_date', 'status', 'created_at']

@admin.register(Member)
class MemberAdmin(admin.ModelAdmin):
    list_display  = ['member_code', 'user', 'gym', 'is_active', 'joined_at']
    list_filter   = ['is_active', 'gym', 'gender']
    search_fields = ['user__email', 'user__full_name', 'member_code']
    inlines       = [SubscriptionInline]
    raw_id_fields = ['user', 'gym']

@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display  = ['member', 'plan', 'status', 'start_date', 'end_date']
    list_filter   = ['status']
