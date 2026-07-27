from django import forms

from apps.emails.models import EmailAccount
from apps.organization.models import Area, Persona


class EmailAccountForm(forms.Form):
    email = forms.EmailField(label="Correo", widget=forms.EmailInput(attrs={"class": "form-control"}))
    password = forms.CharField(
        label="Contrasena",
        widget=forms.PasswordInput(attrs={"class": "form-control"}, render_value=True),
    )
    category = forms.ChoiceField(
        label="Categoria",
        choices=EmailAccount.Category.choices,
        widget=forms.Select(attrs={"class": "form-select", "id": "id_category"}),
    )
    email_type = forms.ChoiceField(
        label="Tipo de correo",
        choices=EmailAccount.EmailType.choices,
        widget=forms.Select(attrs={"class": "form-select", "id": "id_email_type"}),
    )
    personal_full_name = forms.CharField(
        label="Nombre del personal",
        required=False,
        widget=forms.TextInput(attrs={"class": "form-control", "list": "personas-datalist"}),
    )
    area = forms.ModelChoiceField(
        label="Area",
        queryset=Area.objects.filter(status=Area.Status.ACTIVE),
        required=False,
        widget=forms.Select(attrs={"class": "form-select searchable-select"}),
    )
    responsible_person = forms.ModelChoiceField(
        label="Encargado",
        queryset=Persona.objects.filter(status=Persona.Status.ACTIVE),
        required=False,
        widget=forms.Select(attrs={"class": "form-select searchable-select"}),
    )
    status = forms.ChoiceField(
        label="Estado",
        choices=EmailAccount.Status.choices,
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    observations = forms.CharField(
        label="Observaciones",
        required=False,
        widget=forms.Textarea(attrs={"class": "form-control", "rows": 3}),
    )
    capacity_mb = forms.IntegerField(label="Capacidad (MB)", required=False, initial=200)
    sharepoint_enabled = forms.BooleanField(label="SharePoint habilitado", required=False)
    teams_enabled = forms.BooleanField(label="Teams habilitado", required=False)

    def clean(self):
        cleaned_data = super().clean()
        category = cleaned_data.get("category")
        if category == EmailAccount.Category.PERSONAL:
            if not cleaned_data.get("personal_full_name", "").strip():
                self.add_error("personal_full_name", "Debe indicar el nombre del personal.")
            if not cleaned_data.get("area"):
                self.add_error("area", "Debe indicar el area del personal.")
        if category == EmailAccount.Category.GENERIC:
            if not cleaned_data.get("area"):
                self.add_error("area", "Un correo generico debe tener un area asignada.")
        return cleaned_data