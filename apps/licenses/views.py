from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.http import HttpResponseForbidden, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from apps.accounts.services import can_create, can_edit, can_view_password, visible_licenses
from apps.common.decorators import superadmin_required
from apps.equipment.models import Host, HostLicenseAssignment
from apps.licenses.forms import LicenseForm, LicenseProductForm
from apps.licenses.models import License, LicenseProduct


def _warn_if_over_capacity(request, license_obj):
    limit = license_obj.effective_device_limit
    if not limit:
        return
    count = license_obj.current_hosts.count()
    if count > limit:
        messages.warning(
            request,
            f"La licencia {license_obj.licensed_email} tiene {count} equipos asignados, superando su limite de {limit}.",
        )


def _close_open_assignments(host):
    today = timezone.now().date()
    for assignment in HostLicenseAssignment.objects.filter(host=host, end_date__isnull=True):
        assignment.end_date = today
        assignment.save()


def _apply_host_assignment(request, license_obj, selected_ids):
    today = timezone.now().date()
    current_ids = set(license_obj.current_hosts.values_list("id", flat=True))
    to_add = selected_ids - current_ids
    to_remove = current_ids - selected_ids

    for host in Host.objects.filter(id__in=to_add):
        host.current_license = license_obj
        host.save()
        HostLicenseAssignment.objects.create(host=host, license=license_obj, start_date=today)

    for host in Host.objects.filter(id__in=to_remove):
        _close_open_assignments(host)
        host.current_license = None
        host.save()

    if to_add:
        _warn_if_over_capacity(request, license_obj)


@login_required
def license_list_view(request):
    licenses = (
        visible_licenses(request.user)
        .select_related("area", "product")
        .prefetch_related("current_hosts")
        .order_by("licensed_email")
    )
    paginator = Paginator(licenses, 20)
    page_obj = paginator.get_page(request.GET.get("page"))
    querystring = request.GET.copy()
    querystring.pop("page", None)
    return render(
        request,
        "licenses/list.html",
        {"page_obj": page_obj, "querystring": querystring.urlencode()},
    )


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

    available_hosts = Host.objects.filter(area=license_obj.area).order_by("hostname")
    assigned_ids = set(license_obj.current_hosts.values_list("id", flat=True))

    if request.method == "POST":
        form = LicenseForm(request.POST, instance=license_obj)
        if form.is_valid():
            license_obj = form.save()
            selected_ids = {int(value) for value in request.POST.getlist("hosts")}
            _apply_host_assignment(request, license_obj, selected_ids)
            messages.success(request, "Licencia actualizada correctamente.")
            return redirect("licenses:list")
    else:
        form = LicenseForm(instance=license_obj)

    return render(
        request,
        "licenses/form.html",
        {
            "form": form,
            "title": "Editar licencia",
            "license": license_obj,
            "available_hosts": available_hosts,
            "assigned_ids": assigned_ids,
        },
    )


@login_required
@require_POST
def reveal_license_password_view(request, pk):
    license_obj = get_object_or_404(License, pk=pk)
    if not can_view_password(request.user, license_obj.area, None):
        return HttpResponseForbidden("No tiene permiso para ver esta contrasena.")
    return JsonResponse({"password": license_obj.password})


@login_required
@superadmin_required
def license_product_list_view(request):
    products = LicenseProduct.objects.order_by("name")
    return render(request, "licenses/product_list.html", {"products": products})


@login_required
@superadmin_required
def license_product_create_view(request):
    if request.method == "POST":
        form = LicenseProductForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("licenses:product_list")
    else:
        form = LicenseProductForm()
    return render(request, "licenses/product_form.html", {"form": form, "title": "Nuevo producto"})


@login_required
@superadmin_required
def license_product_edit_view(request, pk):
    product = get_object_or_404(LicenseProduct, pk=pk)
    if request.method == "POST":
        form = LicenseProductForm(request.POST, instance=product)
        if form.is_valid():
            form.save()
            return redirect("licenses:product_list")
    else:
        form = LicenseProductForm(instance=product)
    return render(request, "licenses/product_form.html", {"form": form, "title": "Editar producto"})