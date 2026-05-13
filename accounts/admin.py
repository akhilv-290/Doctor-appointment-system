from django.contrib import admin
from. models import Patient,Doctor,CustomUser
from django.contrib.auth.admin import UserAdmin
# Register your models here.

class CustomUserAdmin(UserAdmin):
    model = CustomUser

    list_display = ('username', 'user_type', 'is_staff')

    fieldsets = UserAdmin.fieldsets + (
        ('User Role', {'fields': ('user_type',)}),
    )

    add_fieldsets = UserAdmin.add_fieldsets + (
        ('User Role', {'fields': ('user_type',)}),
    )

admin.site.register(CustomUser, CustomUserAdmin)
admin.site.register(Patient)
admin.site.register(Doctor)

