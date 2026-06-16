from django.contrib import admin

from .models import Attendance


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ('member', 'gym', 'check_in', 'check_out', 'logged_by')
    list_filter = ('gym', 'logged_by')
    search_fields = ('member__member_code', 'member__user__email')
