from django.contrib import admin
from .models import Announcement, Gym, Staff, Amenity, GymImage


class AmenityInline(admin.TabularInline):
    model = Amenity
    extra = 0


class GymImageInline(admin.TabularInline):
    model = GymImage
    extra = 0


class StaffInline(admin.TabularInline):
    model = Staff
    extra = 0
    raw_id_fields = ['user']


@admin.register(Gym)
class GymAdmin(admin.ModelAdmin):
    list_display = ['name', 'city', 'is_active', 'created_at']
    list_filter = ['is_active', 'city']
    search_fields = ['name', 'email', 'city']
    inlines = [AmenityInline, GymImageInline, StaffInline]
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Staff)
class StaffAdmin(admin.ModelAdmin):
    list_display = ['user', 'gym', 'designation', 'is_active']
    list_filter = ['is_active', 'designation']


admin.site.register(Announcement)
