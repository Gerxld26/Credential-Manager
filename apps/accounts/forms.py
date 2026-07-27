from django import forms

from apps.accounts.models import AreaPermission, Usuario


class UsuarioForm(forms.ModelForm):
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={"class": "form-control"}),
        required=False,
        help_text="Dejar en blanco para no cambiar la contrasena al editar.",
    )

    class Meta:
        model = Usuario
        fields = [
            "username",
            "person",
            "role",
            "has_all_areas_access",
            "can_view_passwords_globally",
            "can_view_own_credentials",
            "status",
        ]
        widgets = {
            "username": forms.TextInput(attrs={"class": "form-control"}),
            "person": forms.Select(attrs={"class": "form-select"}),
            "role": forms.Select(attrs={"class": "form-select"}),
            "status": forms.Select(attrs={"class": "form-select"}),
        }

    def save(self, commit=True):
        user = super().save(commit=False)
        password = self.cleaned_data.get("password")
        if password:
            user.set_password(password)
        if commit:
            user.save()
        return user


class AreaPermissionForm(forms.ModelForm):
    class Meta:
        model = AreaPermission
        fields = ["area", "can_view_metadata", "can_view_password", "can_create", "can_edit"]
        widgets = {"area": forms.Select(attrs={"class": "form-select"})}