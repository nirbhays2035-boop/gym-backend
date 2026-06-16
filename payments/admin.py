from django.contrib import admin

from .models import MembershipCard, Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('invoice_number', 'member', 'amount', 'status', 'created_at')
    list_filter = ('status', 'currency')
    search_fields = ('invoice_number', 'razorpay_order_id', 'member__user__email')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(MembershipCard)
class MembershipCardAdmin(admin.ModelAdmin):
    list_display = ('member', 'generated_at')
    search_fields = ('member__member_code', 'member__user__email')
