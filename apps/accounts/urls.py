from django.urls import path

from apps.accounts.views import (
    permission_create_view,
    permission_edit_view,
    permission_list_view,
    user_create_view,
    user_edit_view,
    user_list_view,
)

app_name = "accounts"

urlpatterns = [
    path("", user_list_view, name="user_list"),
    path("nuevo/", user_create_view, name="user_create"),
    path("<int:pk>/editar/", user_edit_view, name="user_edit"),
    path("<int:pk>/permisos/", permission_list_view, name="permission_list"),
    path("<int:pk>/permisos/nuevo/", permission_create_view, name="permission_create"),
    path("<int:pk>/permisos/<int:permission_id>/editar/", permission_edit_view, name="permission_edit"),
]