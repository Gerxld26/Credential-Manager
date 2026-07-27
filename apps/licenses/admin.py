from django.contrib import admin

from apps.common.admin import NoDeleteModelAdmin
from apps.licenses.models import License, LicenseProduct


@admin.register(License)
class LicenseAdmin(NoDeleteModelAdmin):
    list_display = ("licensed_email", "product", "area", "status", "expiration_date")
    list_filter = ("area", "product", "status")
    search_fields = ("licensed_email",)


@admin.register(LicenseProduct)
class LicenseProductAdmin(NoDeleteModelAdmin):
    list_display = ("name", "status")