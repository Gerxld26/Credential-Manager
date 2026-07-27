from django.urls import path

from apps.authentication.views import CredentialManagerLoginView, CredentialManagerLogoutView

app_name = "authentication"

urlpatterns = [
    path("login/", CredentialManagerLoginView.as_view(), name="login"),
    path("logout/", CredentialManagerLogoutView.as_view(), name="logout"),
]