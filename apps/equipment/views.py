from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render

from apps.accounts.services import can_create, can_edit, visible_hosts
from apps.equipment.forms import HostForm
from apps.equipment.models import Host, HostLicenseAssignment


@login_required
def host_list_view(request):
    hosts = visible_hosts(request.user).select_related("area", "current_license", "email_account")
    return render(request, "equipment/list.html", {"hosts": hosts})


@login_required
def host_create_view(request):
    if request.method == "POST":
        form = HostForm(request.POST)
        if form.is_valid():
            area = form.cleaned_data["area"]
            if not can_create(request.user, area):
                return HttpResponseForbidden("No tiene permiso para crear equipos en esta area.")
            host = form.save()
            if host.current_license_id:
                HostLicenseAssignment.objects.create(
                    host=host, license=host.current_license, start_date=host.created_at.date()
                )
            messages.success(request, "Equipo creado correctamente.")
            return redirect("equipment:list")
    else:
        form = HostForm()
    return render(request, "equipment/form.html", {"form": form})


@login_required
def host_edit_view(request, pk):
    host = get_object_or_404(Host, pk=pk)
    if not can_edit(request.user, host.area):
        return HttpResponseForbidden("No tiene permiso para editar este equipo.")
    previous_license_id = host.current_license_id
    if request.method == "POST":
        form = HostForm(request.POST, instance=host)
        if form.is_valid():
            new_area = form.cleaned_data["area"]
            if not can_edit(request.user, new_area):
                return HttpResponseForbidden("No tiene permiso para editar equipos en esta area.")
            new_license = form.cleaned_data.get("current_license")
            if new_license:
                conflicting_host = Host.objects.filter(current_license=new_license).exclude(pk=host.pk).first()
                if conflicting_host:
                    messages.warning(
                        request,
                        f"Esta licencia ya estaba asignada a {conflicting_host.hostname}; se reasignara a este equipo.",
                    )
            host = form.save()
            if host.current_license_id != previous_license_id:
                HostLicenseAssignment.objects.filter(host=host, end_date__isnull=True).update(
                    end_date=host.updated_at.date()
                )
                if host.current_license_id:
                    HostLicenseAssignment.objects.create(
                        host=host, license=host.current_license, start_date=host.updated_at.date()
                    )
            messages.success(request, "Equipo actualizado correctamente.")
            return redirect("equipment:list")
    else:
        form = HostForm(instance=host)
    return render(request, "equipment/form.html", {"form": form, "host": host})