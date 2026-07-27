from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("apps.dashboard.urls")),
    path("", include("apps.authentication.urls")),
    path("correos/", include("apps.emails.urls")),
    path("backups/", include("apps.backups.urls")),
    path("licencias/", include("apps.licenses.urls")),
    path("equipos/", include("apps.equipment.urls")),
    path("usuarios/", include("apps.accounts.urls")),
    path("areas/", include("apps.organization.urls")),
]