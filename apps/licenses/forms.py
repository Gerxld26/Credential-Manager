from django import forms

from apps.licenses.models import License, LicenseProduct


class LicenseForm(forms.ModelForm):
    class Meta:
        model = License
        fields = [
            "product", "area", "licensed_email", "password",
            "purchase_date", "expiration_date", "device_limit", "status", "observations",
        ]
        widgets = {
            "product": forms.Select(attrs={"class": "form-select searchable-select"}),
            "purchase_date": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            "expiration_date": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            "device_limit": forms.NumberInput(attrs={"class": "form-control", "min": 1}),
            "area": forms.Select(attrs={"class": "form-select searchable-select"}),
            "status": forms.Select(attrs={"class": "form-select"}),
            "licensed_email": forms.EmailInput(attrs={"class": "form-control"}),
            "password": forms.TextInput(attrs={"class": "form-control"}),
            "observations": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
        }
        labels = {
            "product": "Producto",
            "area": "Area",
            "licensed_email": "Correo de la licencia",
            "password": "Contrasena",
            "purchase_date": "Fecha de compra",
            "expiration_date": "Fecha de caducidad",
            "device_limit": "Limite de equipos (opcional)",
            "status": "Estado",
            "observations": "Observaciones",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["product"].queryset = LicenseProduct.objects.filter(status=LicenseProduct.Status.ACTIVE)
        self.fields["product"].required = True
        self.fields["device_limit"].required = False


class LicenseProductForm(forms.ModelForm):
    class Meta:
        model = LicenseProduct
        fields = ["name", "default_device_limit", "status"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "default_device_limit": forms.NumberInput(attrs={"class": "form-control", "min": 1}),
            "status": forms.Select(attrs={"class": "form-select"}),
        }
        labels = {
            "name": "Nombre del producto",
            "default_device_limit": "Limite de equipos por defecto",
            "status": "Estado",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["default_device_limit"].required = False