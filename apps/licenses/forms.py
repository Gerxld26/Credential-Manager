from django import forms

from apps.licenses.models import License


class LicenseForm(forms.ModelForm):
    class Meta:
        model = License
        fields = ["area", "licensed_email", "password", "license_type", "purchase_date", "expiration_date", "status", "observations"]
        widgets = {
            "purchase_date": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            "expiration_date": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            "area": forms.Select(attrs={"class": "form-select"}),
            "license_type": forms.Select(attrs={"class": "form-select"}),
            "status": forms.Select(attrs={"class": "form-select"}),
            "licensed_email": forms.EmailInput(attrs={"class": "form-control"}),
            "password": forms.TextInput(attrs={"class": "form-control"}),
            "observations": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
        }