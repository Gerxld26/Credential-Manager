from django.db import models
from django.utils import timezone
from simple_history.models import HistoricalRecords

from apps.common.fields import EncryptedCharField
from apps.organization.models import Area


class LicenseProduct(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Activo"
        INACTIVE = "INACTIVE", "Inactivo"

    name = models.CharField(max_length=100, unique=True)
    default_device_limit = models.PositiveIntegerField(
        null=True, blank=True, help_text="Numero maximo de equipos por licencia de este producto (ej. Microsoft 365 = 5, Adobe Creative Cloud = 2)."
    )
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    history = HistoricalRecords()

    class Meta:
        verbose_name = "Producto de Licencia"
        verbose_name_plural = "Productos de Licencia"

    def __str__(self):
        return self.name


class License(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Activa"
        INACTIVE = "INACTIVE", "Inactiva"
        EXPIRED = "EXPIRED", "Caducada"

    product = models.ForeignKey(
        LicenseProduct, on_delete=models.PROTECT, related_name="licenses", null=True, blank=True
    )
    area = models.ForeignKey(Area, on_delete=models.PROTECT, related_name="licenses")
    licensed_email = models.EmailField()
    password = EncryptedCharField()
    purchase_date = models.DateField(null=True, blank=True)
    expiration_date = models.DateField(null=True, blank=True)
    device_limit = models.PositiveIntegerField(
        null=True, blank=True, help_text="Deja vacio para usar el limite por defecto del producto."
    )
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE)
    observations = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    history = HistoricalRecords()

    class Meta:
        verbose_name = "Licencia"
        verbose_name_plural = "Licencias"

    def __str__(self):
        product_name = self.product.name if self.product_id else "Sin producto"
        return f"{self.licensed_email} ({product_name})"

    @property
    def days_until_expiration(self):
        if not self.expiration_date:
            return None
        return (self.expiration_date - timezone.now().date()).days

    @property
    def effective_device_limit(self):
        if self.device_limit:
            return self.device_limit
        if self.product_id and self.product.default_device_limit:
            return self.product.default_device_limit
        return None