from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Service, Booking
@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (("QueueWise", {"fields": ("user_type", "counter_name")}),)
    add_fieldsets = UserAdmin.add_fieldsets + (("QueueWise", {"fields": ("user_type", "counter_name")}),)
admin.site.register(Service)
admin.site.register(Booking)
