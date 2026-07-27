from django.db import models
from simple_history.models import HistoricalRecords
from apps.emails.models import EmailAccount
from apps.licenses.models import License
from apps.organization.models import Area


class Host(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Activo"
        INACTIVE = "INACTIVE", "Inactivo"
        SUSPENDED = "SUSPENDED", "Suspendido"
        TERMINATED = "TERMINATED", "Cesado"

    hostname = models.CharField(max_length=100, unique=True)
    user = models.CharField(max_length=150, blank=True)
    area = models.ForeignKey(Area, on_delete=models.PROTECT, related_name="hosts")
    current_license = models.OneToOneField(
        License, on_delete=models.PROTECT, related_name="current_host", null=True, blank=True
    )
    email_account = models.ForeignKey(
        EmailAccount, on_delete=models.PROTECT, related_name="hosts", null=True, blank=True
    )
    observations = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    history = HistoricalRecords()

    class Meta:
        verbose_name = "Host"
        verbose_name_plural = "Hosts"

    def __str__(self):
        return self.hostname


class HostLicenseAssignment(models.Model):
    host = models.ForeignKey(Host, on_delete=models.PROTECT, related_name="license_assignments")
    license = models.ForeignKey(License, on_delete=models.PROTECT, related_name="host_assignments")
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)

    history = HistoricalRecords()

    class Meta:
        verbose_name = "Asignacion de Licencia a Host"
        verbose_name_plural = "Asignaciones de Licencia a Host"
        ordering = ["-start_date"]

    def __str__(self):
        return f"{self.host.hostname} - {self.license.licensed_email}"