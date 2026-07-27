from django.contrib.auth.views import LoginView, LogoutView

from apps.authentication.forms import CredentialManagerLoginForm


class CredentialManagerLoginView(LoginView):
    template_name = "authentication/login.html"
    authentication_form = CredentialManagerLoginForm


class CredentialManagerLogoutView(LogoutView):
    pass