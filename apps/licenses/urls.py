from django.urls import path

from apps.licenses.views import (
    license_create_view,
    license_edit_view,
    license_list_view,
    license_product_create_view,
    license_product_edit_view,
    license_product_list_view,
    reveal_license_password_view,
)

app_name = "licenses"

urlpatterns = [
    path("", license_list_view, name="list"),
    path("nueva/", license_create_view, name="create"),
    path("<int:pk>/editar/", license_edit_view, name="edit"),
    path("<int:pk>/contrasena/", reveal_license_password_view, name="reveal_password"),
    path("productos/", license_product_list_view, name="product_list"),
    path("productos/nuevo/", license_product_create_view, name="product_create"),
    path("productos/<int:pk>/editar/", license_product_edit_view, name="product_edit"),
]