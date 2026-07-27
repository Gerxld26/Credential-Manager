from django import forms

from apps.equipment.models import Host
from apps.licenses.models import License


class HostForm(forms.ModelForm):
    class Meta:
        model = Host
        fields = ["hostname", "user", "area", "current_license", "status", "observations"]
        widgets = {
            "hostname": forms.TextInput(attrs={"class": "form-control"}),
            "user": forms.TextInput(attrs={"class": "form-control"}),
            "area": forms.Select(attrs={"class": "form-select searchable-select"}),
            "current_license": forms.Select(attrs={"class": "form-select searchable-select"}),
            "status": forms.Select(attrs={"class": "form-select"}),
            "observations": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
        }
        labels = {
            "hostname": "Nombre del equipo",
            "user": "Nombre del personal",
            "area": "Area",
            "current_license": "Licencia asignada",
            "status": "Estado",
            "observations": "Observaciones",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        license_queryset = License.objects.filter(status=License.Status.ACTIVE)
        if self.instance and self.instance.pk and self.instance.current_license_id:
            if not license_queryset.filter(pk=self.instance.current_license_id).exists():
                license_queryset = license_queryset | License.objects.filter(pk=self.instance.current_license_id)
        self.fields["current_license"].queryset = license_queryset.order_by("licensed_email")