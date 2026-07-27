from django.contrib import admin

from apps.common.admin import NoDeleteModelAdmin
from apps.equipment.models import Host, HostLicenseAssignment


@admin.register(Host)
class HostAdmin(NoDeleteModelAdmin):
    list_display = ("hostname", "user", "area", "current_license", "email_account", "status")
    list_filter = ("area", "status")
    search_fields = ("hostname", "user")


@admin.register(HostLicenseAssignment)
class HostLicenseAssignmentAdmin(NoDeleteModelAdmin):
    list_display = ("host", "license", "start_date", "end_date")