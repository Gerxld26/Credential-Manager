from django import forms

from apps.organization.models import Area


class AreaForm(forms.ModelForm):
    class Meta:
        model = Area
        fields = ["sede", "name", "parent", "is_it_support_area", "status"]
        widgets = {
            "sede": forms.Select(attrs={"class": "form-select"}),
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "parent": forms.Select(attrs={"class": "form-select"}),
            "status": forms.Select(attrs={"class": "form-select"}),
        }
        labels = {
            "sede": "Sede",
            "name": "Nombre del area",
            "parent": "Area padre (opcional)",
            "is_it_support_area": "Es el area de Soporte TI",
            "status": "Estado",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        queryset = Area.objects.filter(status=Area.Status.ACTIVE, parent__isnull=True).order_by(
            "sede__name", "name"
        )
        if self.instance and self.instance.pk:
            queryset = queryset.exclude(pk=self.instance.pk)
        self.fields["parent"].queryset = queryset
        self.fields["parent"].required = False