from django.db import models
from django.utils import timezone
from simple_history.models import HistoricalRecords

from apps.common.fields import EncryptedCharField
from apps.organization.models import Area


class License(models.Model):
    class LicenseType(models.TextChoices):
        M365_APPS = "M365_APPS", "Microsoft 365 Apps"
        M365_E1 = "M365_E1", "Microsoft 365 E1"
        M365_E3 = "M365_E3", "Microsoft 365 E3"

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Activa"
        INACTIVE = "INACTIVE", "Inactiva"
        EXPIRED = "EXPIRED", "Caducada"

    area = models.ForeignKey(Area, on_delete=models.PROTECT, related_name="licenses")
    licensed_email = models.EmailField()
    password = EncryptedCharField()
    license_type = models.CharField(max_length=20, choices=LicenseType.choices)
    purchase_date = models.DateField()
    expiration_date = models.DateField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE)
    observations = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    history = HistoricalRecords()

    class Meta:
        verbose_name = "Licencia"
        verbose_name_plural = "Licencias"

    def __str__(self):
        return f"{self.licensed_email} ({self.get_license_type_display()})"

    @property
    def days_until_expiration(self):
        return (self.expiration_date - timezone.now().date()).days