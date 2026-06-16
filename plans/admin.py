# pyrefly: ignore [missing-import]
from django.contrib import admin
from .models import MembershipPlan

@admin.register(MembershipPlan)
class PlanAdmin(admin.ModelAdmin):
    list_display  = ['name', 'gym', 'price', 'duration_days', 'is_active', 'is_featured']
    list_filter   = ['is_active', 'is_featured', 'gym']
    search_fields = ['name', 'gym__name']
