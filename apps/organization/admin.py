from django.contrib import admin

from apps.common.admin import NoDeleteModelAdmin
from apps.organization.models import Area, AreaAssignment, Persona, Sede


@admin.register(Sede)
class SedeAdmin(NoDeleteModelAdmin):
    list_display = ("name", "code", "status")


@admin.register(Area)
class AreaAdmin(NoDeleteModelAdmin):
    list_display = ("name", "sede", "status", "is_it_support_area")
    list_filter = ("sede", "status")


@admin.register(Persona)
class PersonaAdmin(NoDeleteModelAdmin):
    list_display = ("full_name", "employee_code", "status")
    search_fields = ("full_name", "employee_code")


@admin.register(AreaAssignment)
class AreaAssignmentAdmin(NoDeleteModelAdmin):
    list_display = ("person", "area", "position", "start_date", "end_date")
    list_filter = ("area",)