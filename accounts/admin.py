from django.contrib import admin
from .models import CustomUser


@admin.register(CustomUser)
class CustomUserAdmin(admin.ModelAdmin):
    list_display = (
        'username',
        'email',
        'role',
        'is_approved',
        'is_active',
    )

    list_filter = (
        'role',
        'is_approved',
        'is_active',
    )

    search_fields = (
        'username',
        'email',
    )

    actions = ['approve_staff']

    def approve_staff(self, request, queryset):
        queryset.filter(role='staff').update(is_approved=True)

    approve_staff.short_description = "Approve selected staff"
