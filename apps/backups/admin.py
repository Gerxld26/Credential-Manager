from django.contrib import admin

from apps.backups.models import Backup
from apps.common.admin import NoDeleteModelAdmin


@admin.register(Backup)
class BackupAdmin(NoDeleteModelAdmin):
    list_display = ("email_account", "pst_filename", "backup_date", "nas_path")
    list_filter = ("backup_date",)
    search_fields = ("email_account__email", "pst_filename")