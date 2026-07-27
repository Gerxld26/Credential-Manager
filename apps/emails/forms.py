from django import forms

from apps.emails.models import EmailAccount
from apps.organization.models import Persona


class EmailAccountForm(forms.ModelForm):
    capacity_mb = forms.IntegerField(label="Capacidad (MB)", required=False, initial=200)
    sharepoint_enabled = forms.BooleanField(label="SharePoint habilitado", required=False)
    teams_enabled = forms.BooleanField(label="Teams habilitado", required=False)

    class Meta:
        model = EmailAccount
        fields = [
            "email",
            "password",
            "category",
            "owner",
            "area",
            "responsible_person",
            "email_type",
            "status",
            "observations",
        ]
        widgets = {
            "email": forms.EmailInput(attrs={"class": "form-control"}),
            "password": forms.PasswordInput(attrs={"class": "form-control"}, render_value=True),
            "category": forms.Select(attrs={"class": "form-select", "id": "id_category"}),
            "owner": forms.Select(attrs={"class": "form-select"}),
            "area": forms.Select(attrs={"class": "form-select"}),
            "responsible_person": forms.Select(attrs={"class": "form-select"}),
            "email_type": forms.Select(attrs={"class": "form-select", "id": "id_email_type"}),
            "status": forms.Select(attrs={"class": "form-select"}),
            "observations": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
        }
        labels = {
            "email": "Correo",
            "password": "Contrasena",
            "category": "Categoria",
            "owner": "Nombre del personal",
            "area": "Area",
            "responsible_person": "Encargado",
            "email_type": "Tipo de correo",
            "status": "Estado",
            "observations": "Observaciones",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["owner"].queryset = Persona.objects.filter(status=Persona.Status.ACTIVE)
        self.fields["responsible_person"].queryset = Persona.objects.filter(status=Persona.Status.ACTIVE)
        self.fields["owner"].required = False
        self.fields["area"].required = False
        self.fields["responsible_person"].required = False
        instance = kwargs.get("instance")
        if instance and instance.pk:
            if instance.email_type == EmailAccount.EmailType.POP and hasattr(instance, "pop_detail"):
                self.fields["capacity_mb"].initial = instance.pop_detail.capacity_mb
                self.fields["sharepoint_enabled"].initial = instance.pop_detail.sharepoint_enabled
            elif instance.email_type == EmailAccount.EmailType.EXCHANGE_E1 and hasattr(instance, "exchange_e1_detail"):
                self.fields["teams_enabled"].initial = instance.exchange_e1_detail.teams_enabled
                self.fields["sharepoint_enabled"].initial = instance.exchange_e1_detail.sharepoint_enabled
            elif instance.email_type == EmailAccount.EmailType.EXCHANGE_E3 and hasattr(instance, "exchange_e3_detail"):
                self.fields["sharepoint_enabled"].initial = instance.exchange_e3_detail.sharepoint_enabled