from django.urls import path

from apps.licenses.views import license_create_view, license_edit_view, license_list_view

app_name = "licenses"

urlpatterns = [
    path("", license_list_view, name="list"),
    path("nueva/", license_create_view, name="create"),
    path("<int:pk>/editar/", license_edit_view, name="edit"),
]