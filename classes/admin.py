from django.contrib import admin
from .models import ClassBooking, GymClass

admin.site.register(GymClass)
admin.site.register(ClassBooking)
