from django import forms

from apps.accounts.models import AreaPermission, Usuario


class UsuarioForm(forms.ModelForm):
    password = forms.CharField(
        label="Contrasena",
        widget=forms.PasswordInput(attrs={"class": "form-control"}),
        required=False,
        help_text="Dejar en blanco para no cambiar la contrasena al editar.",
    )

    class Meta:
        model = Usuario
        fields = [
            "username",
            "email",
            "person",
            "role",
            "has_all_areas_access",
            "can_view_passwords_globally",
            "can_view_own_credentials",
            "status",
        ]
        widgets = {
            "username": forms.TextInput(attrs={"class": "form-control"}),
            "email": forms.EmailInput(attrs={"class": "form-control"}),
            "person": forms.Select(attrs={"class": "form-select searchable-select"}),
            "role": forms.Select(attrs={"class": "form-select"}),
            "has_all_areas_access": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "can_view_passwords_globally": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "can_view_own_credentials": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "status": forms.Select(attrs={"class": "form-select"}),
        }
        labels = {
            "username": "Nombre de usuario",
            "email": "Correo de contacto",
            "person": "Persona vinculada (opcional)",
            "role": "Rol",
            "has_all_areas_access": "Acceso a todas las areas",
            "can_view_passwords_globally": "Puede ver todas las contrasenas",
            "can_view_own_credentials": "Puede ver sus propias credenciales",
            "status": "Estado",
        }
        help_texts = {
            "person": (
                "Vincula esta cuenta con su registro de Persona para aplicar la regla de que un "
                "usuario no puede ver sus propias credenciales. Dejalo vacio si no aplica."
            ),
            "has_all_areas_access": "Si se marca, vera todas las areas sin necesidad de asignar permisos una por una.",
            "can_view_passwords_globally": "Si se marca, puede ver cualquier contrasena sin restriccion de area.",
            "can_view_own_credentials": (
                "Por defecto un usuario NO puede ver sus propias credenciales aunque tenga permiso "
                "sobre esa area. Marca esto para exceptuarlo de esa regla."
            ),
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
        widgets = {
            "area": forms.Select(attrs={"class": "form-select searchable-select"}),
            "can_view_metadata": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "can_view_password": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "can_create": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "can_edit": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }
        labels = {
            "area": "Area",
            "can_view_metadata": "Puede ver informacion general (sin contrasena)",
            "can_view_password": "Puede ver la contrasena",
            "can_create": "Puede crear registros",
            "can_edit": "Puede editar registros",
        }