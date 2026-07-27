from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from apps.accounts.forms import AreaPermissionForm, UsuarioForm
from apps.accounts.models import AreaPermission, Usuario
from apps.common.decorators import superadmin_required


@login_required
@superadmin_required
def user_list_view(request):
    users = Usuario.objects.all().order_by("username")
    return render(request, "accounts/user_list.html", {"users": users})


@login_required
@superadmin_required
def user_create_view(request):
    if request.method == "POST":
        form = UsuarioForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("accounts:user_list")
    else:
        form = UsuarioForm()
    return render(request, "accounts/user_form.html", {"form": form, "title": "Nuevo usuario"})


@login_required
@superadmin_required
def user_edit_view(request, pk):
    user_obj = get_object_or_404(Usuario, pk=pk)
    if request.method == "POST":
        form = UsuarioForm(request.POST, instance=user_obj)
        if form.is_valid():
            form.save()
            return redirect("accounts:user_list")
    else:
        form = UsuarioForm(instance=user_obj)
    return render(request, "accounts/user_form.html", {"form": form, "title": f"Editar {user_obj.username}"})


@login_required
@superadmin_required
def permission_list_view(request, pk):
    user_obj = get_object_or_404(Usuario, pk=pk)
    permissions = user_obj.area_permissions.select_related("area").all()
    return render(request, "accounts/permission_list.html", {"target_user": user_obj, "permissions": permissions})


@login_required
@superadmin_required
def permission_create_view(request, pk):
    user_obj = get_object_or_404(Usuario, pk=pk)
    if request.method == "POST":
        form = AreaPermissionForm(request.POST)
        if form.is_valid():
            permission = form.save(commit=False)
            permission.user = user_obj
            permission.granted_by = request.user
            permission.save()
            return redirect("accounts:permission_list", pk=user_obj.pk)
    else:
        form = AreaPermissionForm()
    return render(
        request,
        "accounts/permission_form.html",
        {"form": form, "title": f"Nuevo permiso para {user_obj.username}", "target_user": user_obj},
    )


@login_required
@superadmin_required
def permission_edit_view(request, pk, permission_id):
    user_obj = get_object_or_404(Usuario, pk=pk)
    permission = get_object_or_404(AreaPermission, pk=permission_id, user=user_obj)
    if request.method == "POST":
        form = AreaPermissionForm(request.POST, instance=permission)
        if form.is_valid():
            form.save()
            return redirect("accounts:permission_list", pk=user_obj.pk)
    else:
        form = AreaPermissionForm(instance=permission)
    return render(
        request,
        "accounts/permission_form.html",
        {"form": form, "title": f"Editar permiso de {user_obj.username}", "target_user": user_obj},
    )