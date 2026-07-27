from django.db import models
from simple_history.models import HistoricalRecords

from apps.emails.models import EmailAccount


class Backup(models.Model):
    email_account = models.ForeignKey(EmailAccount, on_delete=models.PROTECT, related_name="backups")
    nas_path = models.CharField(max_length=255)
    pst_filename = models.CharField(max_length=150)
    backup_date = models.DateField()
    observations = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    history = HistoricalRecords()

    class Meta:
        verbose_name = "Backup"
        verbose_name_plural = "Backups"
        ordering = ["-backup_date"]

    def __str__(self):
        return f"{self.email_account.email} - {self.backup_date}"