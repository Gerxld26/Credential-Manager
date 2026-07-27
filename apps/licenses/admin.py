from django.contrib import admin

from apps.common.admin import NoDeleteModelAdmin
from apps.licenses.models import License


@admin.register(License)
class LicenseAdmin(NoDeleteModelAdmin):
    list_display = ("licensed_email", "area", "license_type", "status", "expiration_date")
    list_filter = ("area", "license_type", "status")
    search_fields = ("licensed_email",)