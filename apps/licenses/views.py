from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render

from apps.accounts.services import can_create, can_edit, visible_licenses
from apps.licenses.forms import LicenseForm
from apps.licenses.models import License


@login_required
def license_list_view(request):
    licenses = visible_licenses(request.user).select_related("area")
    return render(request, "licenses/list.html", {"licenses": licenses})


@login_required
def license_create_view(request):
    if request.method == "POST":
        form = LicenseForm(request.POST)
        if form.is_valid():
            area = form.cleaned_data["area"]
            if not can_create(request.user, area):
                return HttpResponseForbidden("No tiene permiso para crear licencias en esta area.")
            form.save()
            return redirect("licenses:list")
    else:
        form = LicenseForm()
    return render(request, "licenses/form.html", {"form": form, "title": "Nueva licencia"})


@login_required
def license_edit_view(request, pk):
    license_obj = get_object_or_404(License, pk=pk)
    if not can_edit(request.user, license_obj.area):
        return HttpResponseForbidden("No tiene permiso para editar esta licencia.")
    if request.method == "POST":
        form = LicenseForm(request.POST, instance=license_obj)
        if form.is_valid():
            form.save()
            return redirect("licenses:list")
    else:
        form = LicenseForm(instance=license_obj)
    return render(request, "licenses/form.html", {"form": form, "title": "Editar licencia"})