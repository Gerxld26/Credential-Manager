from django.urls import path

from apps.organization import views

app_name = "organization"

urlpatterns = [
    path("", views.area_list_view, name="area_list"),
    path("nueva/", views.area_create_view, name="area_create"),
    path("<int:pk>/editar/", views.area_edit_view, name="area_edit"),
]