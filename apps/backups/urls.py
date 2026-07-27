from django.urls import path

from apps.backups.views import backup_list_view

app_name = "backups"

urlpatterns = [
    path("<int:pk>/", backup_list_view, name="list"),
]