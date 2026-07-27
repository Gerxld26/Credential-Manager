from django import forms

from apps.equipment.models import Host


class HostForm(forms.ModelForm):
    class Meta:
        model = Host
        fields = ["hostname", "user", "area", "current_license", "email_account", "status", "observations"]
        widgets = {
            "hostname": forms.TextInput(attrs={"class": "form-control"}),
            "user": forms.TextInput(attrs={"class": "form-control"}),
            "area": forms.Select(attrs={"class": "form-select"}),
            "current_license": forms.Select(attrs={"class": "form-select"}),
            "email_account": forms.Select(attrs={"class": "form-select"}),
            "status": forms.Select(attrs={"class": "form-select"}),
            "observations": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
        }
        labels = {
            "hostname": "Nombre del equipo",
            "user": "Nombre del personal",
            "area": "Area",
            "current_license": "Licencia asignada",
            "email_account": "Correo configurado",
            "status": "Estado",
            "observations": "Observaciones",
        }