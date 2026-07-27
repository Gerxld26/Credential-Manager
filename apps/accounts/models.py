from django.contrib.auth.models import AbstractUser
from django.db import models
from simple_history.models import HistoricalRecords

from apps.organization.models import Area, Persona


class Usuario(AbstractUser):
    class Role(models.TextChoices):
        SUPERADMIN = "SUPERADMIN", "Superadmin"
        ADMIN = "ADMIN", "Administrador"
        CUSTOM = "CUSTOM", "Personalizado"

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Activo"
        INACTIVE = "INACTIVE", "Inactivo"

    person = models.ForeignKey(
        Persona,
        on_delete=models.PROTECT,
        related_name="system_accounts",
        null=True,
        blank=True,
    )
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.CUSTOM)
    has_all_areas_access = models.BooleanField(default=False)
    can_view_passwords_globally = models.BooleanField(default=False)
    can_view_own_credentials = models.BooleanField(default=False)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE)

    history = HistoricalRecords()

    class Meta:
        verbose_name = "Usuario"
        verbose_name_plural = "Usuarios"

    def save(self, *args, **kwargs):
        if self.is_superuser:
            self.role = self.Role.SUPERADMIN
            self.has_all_areas_access = True
            self.can_view_passwords_globally = True
        super().save(*args, **kwargs)

    def __str__(self):
        return self.username


class AreaPermission(models.Model):
    user = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name="area_permissions")
    area = models.ForeignKey(Area, on_delete=models.CASCADE, related_name="user_permissions")
    can_view_metadata = models.BooleanField(default=True)
    can_view_password = models.BooleanField(default=False)
    can_create = models.BooleanField(default=False)
    can_edit = models.BooleanField(default=False)
    granted_by = models.ForeignKey(
        Usuario,
        on_delete=models.PROTECT,
        related_name="permissions_granted",
    )
    granted_at = models.DateTimeField(auto_now_add=True)

    history = HistoricalRecords()

    class Meta:
        verbose_name = "Permiso por Area"
        verbose_name_plural = "Permisos por Area"
        constraints = [
            models.UniqueConstraint(fields=["user", "area"], name="unique_permission_per_user_area"),
        ]

    def __str__(self):
        return f"{self.user.username} - {self.area.name}"
