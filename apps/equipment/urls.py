from django.urls import path

from apps.equipment.views import host_create_view, host_edit_view, host_list_view

app_name = "equipment"

urlpatterns = [
    path("", host_list_view, name="list"),
    path("nuevo/", host_create_view, name="create"),
    path("<int:pk>/editar/", host_edit_view, name="edit"),
]