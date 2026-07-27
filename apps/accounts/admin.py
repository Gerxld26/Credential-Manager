from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from apps.accounts.models import AreaPermission, Usuario


@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        (
            "Credential Manager",
            {
                "fields": (
                    "person",
                    "role",
                    "has_all_areas_access",
                    "can_view_passwords_globally",
                    "can_view_own_credentials",
                    "status",
                )
            },
        ),
    )
    list_display = ("username", "role", "status", "has_all_areas_access")


@admin.register(AreaPermission)
class AreaPermissionAdmin(admin.ModelAdmin):
    list_display = ("user", "area", "can_view_metadata", "can_view_password", "can_create", "can_edit")
    list_filter = ("area",)
