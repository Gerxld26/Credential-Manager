from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from apps.accounts.services import can_create, can_edit, visible_hosts
from apps.equipment.forms import HostForm
from apps.equipment.models import Host, HostLicenseAssignment
from apps.organization.models import Area
from django.db import models


def _close_open_assignments(host):
    today = timezone.now().date()
    for assignment in HostLicenseAssignment.objects.filter(host=host, end_date__isnull=True):
        assignment.end_date = today
        assignment.save()


def _warn_if_over_capacity(request, license_obj):
    if not license_obj:
        return
    limit = license_obj.effective_device_limit
    if not limit:
        return
    count = license_obj.current_hosts.count()
    if count > limit:
        messages.warning(
            request,
            f"La licencia {license_obj.licensed_email} tiene {count} equipos asignados, superando su limite de {limit}.",
        )


@login_required
def host_list_view(request):
    hosts = visible_hosts(request.user).select_related("area", "current_license")
    search = request.GET.get("q", "").strip()
    area_id = request.GET.get("area", "").strip()
    status = request.GET.get("status", "").strip()

    if search:
        hosts = hosts.filter(models.Q(hostname__icontains=search) | models.Q(user__icontains=search))
    if area_id:
        hosts = hosts.filter(area_id=area_id)
    if status:
        hosts = hosts.filter(status=status)

    hosts = hosts.order_by("hostname")
    paginator = Paginator(hosts, 20)
    page_obj = paginator.get_page(request.GET.get("page"))
    querystring = request.GET.copy()
    querystring.pop("page", None)

    visible_area_ids = visible_hosts(request.user).values_list("area_id", flat=True).distinct()
    areas = Area.objects.filter(id__in=visible_area_ids).order_by("name")

    return render(
        request,
        "equipment/list.html",
        {
            "page_obj": page_obj,
            "areas": areas,
            "search": search,
            "selected_area": area_id,
            "selected_status": status,
            "status_choices": Host.Status.choices,
            "querystring": querystring.urlencode(),
        },
    )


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
                _warn_if_over_capacity(request, host.current_license)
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
            host = form.save()
            if host.current_license_id != previous_license_id:
                _close_open_assignments(host)
                if host.current_license_id:
                    HostLicenseAssignment.objects.create(
                        host=host, license=host.current_license, start_date=host.updated_at.date()
                    )
            if host.current_license_id:
                _warn_if_over_capacity(request, host.current_license)
            messages.success(request, "Equipo actualizado correctamente.")
            return redirect("equipment:list")
    else:
        form = HostForm(instance=host)
    return render(request, "equipment/form.html", {"form": form, "host": host})