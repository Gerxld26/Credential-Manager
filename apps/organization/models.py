from django.core.exceptions import ValidationError
from django.db import models
from simple_history.models import HistoricalRecords


class Sede(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Activa"
        INACTIVE = "INACTIVE", "Inactiva"

    name = models.CharField(max_length=150, unique=True)
    code = models.CharField(max_length=20, unique=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    history = HistoricalRecords()

    class Meta:
        verbose_name = "Sede"
        verbose_name_plural = "Sedes"

    def __str__(self):
        return self.name


class Area(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Activa"
        INACTIVE = "INACTIVE", "Inactiva"

    sede = models.ForeignKey(Sede, on_delete=models.PROTECT, related_name="areas")
    name = models.CharField(max_length=150)
    parent = models.ForeignKey(
        "self", on_delete=models.PROTECT, related_name="sub_areas", null=True, blank=True
    )
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE)
    is_it_support_area = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    history = HistoricalRecords()

    class Meta:
        verbose_name = "Area"
        verbose_name_plural = "Areas"
        ordering = ["name"]
        constraints = [
            models.UniqueConstraint(fields=["sede", "name"], name="unique_area_name_per_sede"),
        ]

    def __str__(self):
        return f"{self.name} ({self.sede.name})"

    def clean(self):
        super().clean()
        if self.parent_id and self.parent_id == self.pk:
            raise ValidationError({"parent": "Un area no puede ser su propia area padre."})
        if self.parent_id and self.parent.parent_id:
            raise ValidationError({"parent": "No se permite mas de un nivel de subdivision (el area padre elegida ya es, a su vez, una subdivision)."})


class Persona(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Activo"
        INACTIVE = "INACTIVE", "Inactivo"
        SUSPENDED = "SUSPENDED", "Suspendido"
        TERMINATED = "TERMINATED", "Cesado"

    full_name = models.CharField(max_length=200)
    employee_code = models.CharField(max_length=50, unique=True, null=True, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    history = HistoricalRecords()

    class Meta:
        verbose_name = "Persona"
        verbose_name_plural = "Personas"
        ordering = ["full_name"]

    def __str__(self):
        return self.full_name

    @property
    def current_assignment(self):
        return self.area_assignments.filter(end_date__isnull=True).order_by("-start_date").first()


class AreaAssignment(models.Model):
    person = models.ForeignKey(Persona, on_delete=models.PROTECT, related_name="area_assignments")
    area = models.ForeignKey(Area, on_delete=models.PROTECT, related_name="person_assignments")
    position = models.CharField(max_length=150)
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    history = HistoricalRecords()

    class Meta:
        verbose_name = "Asignacion de Area"
        verbose_name_plural = "Asignaciones de Area"
        ordering = ["-start_date"]

    def __str__(self):
        return f"{self.person.full_name} - {self.area.name} ({self.start_date} a {self.end_date or 'actual'})"