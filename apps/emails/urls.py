from django.urls import path

from apps.emails.views import email_create_view, email_edit_view, email_list_view, reveal_password_view

app_name = "emails"

urlpatterns = [
    path("", email_list_view, name="list"),
    path("nueva/", email_create_view, name="create"),
    path("<int:pk>/editar/", email_edit_view, name="edit"),
    path("<int:pk>/reveal-password/", reveal_password_view, name="reveal_password"),
]