from django.core.exceptions import ValidationError
from django.db import models
from simple_history.models import HistoricalRecords

from apps.common.fields import EncryptedCharField
from apps.organization.models import Area, Persona


class EmailAccountQuerySet(models.QuerySet):
    def for_areas(self, areas):
        return self.filter(
            models.Q(category="GENERIC", area__in=areas)
            | models.Q(
                category="PERSONAL",
                owner__area_assignments__area__in=areas,
                owner__area_assignments__end_date__isnull=True,
            )
        ).distinct()


class EmailAccount(models.Model):
    class Category(models.TextChoices):
        PERSONAL = "PERSONAL", "Personal"
        GENERIC = "GENERIC", "Generico"

    class EmailType(models.TextChoices):
        POP = "POP", "POP (Zimbra)"
        EXCHANGE_E1 = "EXCHANGE_E1", "Exchange E1"
        EXCHANGE_E3 = "EXCHANGE_E3", "Exchange E3"

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Activo"
        INACTIVE = "INACTIVE", "Inactivo"
        SUSPENDED = "SUSPENDED", "Suspendido"
        TERMINATED = "TERMINATED", "Cesado"

    email = models.EmailField(unique=True)
    password = EncryptedCharField()
    category = models.CharField(max_length=20, choices=Category.choices)
    email_type = models.CharField(max_length=20, choices=EmailType.choices)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE)
    observations = models.TextField(blank=True)
    owner = models.ForeignKey(
        Persona, on_delete=models.PROTECT, related_name="personal_emails", null=True, blank=True
    )
    area = models.ForeignKey(
        Area, on_delete=models.PROTECT, related_name="generic_emails", null=True, blank=True
    )
    responsible_person = models.ForeignKey(
        Persona, on_delete=models.PROTECT, related_name="responsible_emails", null=True, blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = EmailAccountQuerySet.as_manager()
    history = HistoricalRecords()

    class Meta:
        verbose_name = "Cuenta de Correo"
        verbose_name_plural = "Cuentas de Correo"

    def __str__(self):
        return self.email

    def clean(self):
        if self.category == self.Category.PERSONAL:
            if not self.owner_id:
                raise ValidationError("Un correo personal debe tener una persona asignada.")
            if self.area_id:
                raise ValidationError("Un correo personal no debe tener area asignada directamente.")
            if self.responsible_person_id:
                raise ValidationError("Un correo personal no debe tener un encargado; el dueno ya es el responsable.")
        if self.category == self.Category.GENERIC:
            if not self.area_id:
                raise ValidationError("Un correo generico debe tener un area asignada.")
            if self.owner_id:
                raise ValidationError("Un correo generico no debe tener una persona como dueno directo.")
            if not self.responsible_person_id:
                raise ValidationError("Un correo generico debe tener un encargado asignado.")

    @property
    def effective_area(self):
        if self.category == self.Category.PERSONAL:
            assignment = self.owner.current_assignment if self.owner_id else None
            return assignment.area if assignment else None
        return self.area


class PopEmailDetail(models.Model):
    email_account = models.OneToOneField(EmailAccount, on_delete=models.CASCADE, related_name="pop_detail")
    capacity_mb = models.PositiveIntegerField(default=200)
    sharepoint_enabled = models.BooleanField(default=False)

    history = HistoricalRecords()

    class Meta:
        verbose_name = "Detalle POP"
        verbose_name_plural = "Detalles POP"

    def __str__(self):
        return f"POP - {self.email_account.email}"


class ExchangeE1Detail(models.Model):
    email_account = models.OneToOneField(
        EmailAccount, on_delete=models.CASCADE, related_name="exchange_e1_detail"
    )
    teams_enabled = models.BooleanField(default=False)
    sharepoint_enabled = models.BooleanField(default=False)

    history = HistoricalRecords()

    class Meta:
        verbose_name = "Detalle Exchange E1"
        verbose_name_plural = "Detalles Exchange E1"

    def __str__(self):
        return f"Exchange E1 - {self.email_account.email}"


class ExchangeE3Detail(models.Model):
    email_account = models.OneToOneField(
        EmailAccount, on_delete=models.CASCADE, related_name="exchange_e3_detail"
    )
    sharepoint_enabled = models.BooleanField(default=False)

    history = HistoricalRecords()

    class Meta:
        verbose_name = "Detalle Exchange E3"
        verbose_name_plural = "Detalles Exchange E3"

    def __str__(self):
        return f"Exchange E3 - {self.email_account.email}"


class GenericEmailAccess(models.Model):
    email_account = models.ForeignKey(EmailAccount, on_delete=models.CASCADE, related_name="access_grants")
    person = models.ForeignKey(Persona, on_delete=models.PROTECT, related_name="generic_email_access")
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)

    history = HistoricalRecords()

    class Meta:
        verbose_name = "Acceso a Correo Generico"
        verbose_name_plural = "Accesos a Correo Generico"
        ordering = ["-start_date"]

    def __str__(self):
        return f"{self.person.full_name} - {self.email_account.email}"