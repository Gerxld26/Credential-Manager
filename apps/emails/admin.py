from django.contrib import admin

from apps.common.admin import NoDeleteModelAdmin
from apps.emails.models import (
    EmailAccount,
    ExchangeE1Detail,
    ExchangeE3Detail,
    GenericEmailAccess,
    PopEmailDetail,
)


@admin.register(EmailAccount)
class EmailAccountAdmin(NoDeleteModelAdmin):
    list_display = ("email", "category", "email_type", "status", "owner", "area", "responsible_person")
    list_filter = ("category", "email_type", "status")
    search_fields = ("email",)


@admin.register(PopEmailDetail)
class PopEmailDetailAdmin(NoDeleteModelAdmin):
    list_display = ("email_account", "capacity_mb", "sharepoint_enabled")


@admin.register(ExchangeE1Detail)
class ExchangeE1DetailAdmin(NoDeleteModelAdmin):
    list_display = ("email_account", "teams_enabled", "sharepoint_enabled")


@admin.register(ExchangeE3Detail)
class ExchangeE3DetailAdmin(NoDeleteModelAdmin):
    list_display = ("email_account", "sharepoint_enabled")


@admin.register(GenericEmailAccess)
class GenericEmailAccessAdmin(NoDeleteModelAdmin):
    list_display = ("email_account", "person", "start_date", "end_date")