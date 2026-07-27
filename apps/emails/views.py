from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count
from django.http import HttpResponseForbidden, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from apps.accounts.models import Usuario
from apps.accounts.services import can_create, can_edit, can_view_password, visible_email_accounts
from apps.emails.forms import EmailAccountForm
from apps.emails.models import EmailAccount, ExchangeE1Detail, ExchangeE3Detail, PopEmailDetail
from apps.equipment.models import Host
from apps.organization.models import Area, AreaAssignment, Persona


def _resolve_owner(name):
    name = name.strip()
    persona = Persona.objects.filter(full_name__iexact=name).first()
    if persona is None:
        persona = Persona.objects.create(full_name=name)
    return persona


def _sync_area_assignment(persona, area):
    current = persona.current_assignment
    if current and current.area_id == area.id:
        return
    today = timezone.now().date()
    if current:
        current.end_date = today
        current.save()
    AreaAssignment.objects.create(person=persona, area=area, position="", start_date=today)


def _save_detail(account, cleaned_data):
    if account.email_type == EmailAccount.EmailType.POP:
        PopEmailDetail.objects.update_or_create(
            email_account=account,
            defaults={
                "capacity_mb": cleaned_data.get("capacity_mb") or 200,
                "sharepoint_enabled": cleaned_data.get("sharepoint_enabled", False),
            },
        )
    elif account.email_type == EmailAccount.EmailType.EXCHANGE_E1:
        ExchangeE1Detail.objects.update_or_create(
            email_account=account,
            defaults={
                "teams_enabled": cleaned_data.get("teams_enabled", False),
                "sharepoint_enabled": cleaned_data.get("sharepoint_enabled", False),
            },
        )
    elif account.email_type == EmailAccount.EmailType.EXCHANGE_E3:
        ExchangeE3Detail.objects.update_or_create(
            email_account=account,
            defaults={"sharepoint_enabled": cleaned_data.get("sharepoint_enabled", False)},
        )


def _apply_form(account, cleaned_data):
    account.email = cleaned_data["email"]
    account.password = cleaned_data["password"]
    account.category = cleaned_data["category"]
    account.email_type = cleaned_data["email_type"]
    account.status = cleaned_data["status"]
    account.observations = cleaned_data.get("observations", "")
    if account.category == EmailAccount.Category.PERSONAL:
        persona = _resolve_owner(cleaned_data["personal_full_name"])
        _sync_area_assignment(persona, cleaned_data["area"])
        account.owner = persona
        account.area = None
        account.responsible_person = None
    elif account.category == EmailAccount.Category.GENERIC:
        account.owner = None
        account.area = cleaned_data["area"]
        account.responsible_person = cleaned_data.get("responsible_person")
    else:
        account.owner = None
        account.area = None
        account.responsible_person = None
    return account


def _is_admin_role(user):
    return user.role in (Usuario.Role.SUPERADMIN, Usuario.Role.ADMIN)


def _apply_email_host_assignment(request, email_account, selected_ids):
    current_ids = set(email_account.hosts.values_list("id", flat=True))
    to_add = selected_ids - current_ids
    to_remove = current_ids - selected_ids

    reassigned_from = []
    for host in Host.objects.select_related("email_account").filter(id__in=to_add):
        if host.email_account_id and host.email_account_id != email_account.id:
            reassigned_from.append((host.hostname, host.email_account.email))
        host.email_account = email_account
        host.save()

    for host in Host.objects.filter(id__in=to_remove):
        host.email_account = None
        host.save()

    for hostname, previous_email in reassigned_from:
        messages.warning(
            request,
            f"El equipo {hostname} estaba asignado al correo {previous_email}; se reasigno a este correo.",
        )


@login_required
def email_list_view(request):
    accounts = (
        visible_email_accounts(request.user)
        .select_related("owner", "area", "responsible_person")
        .annotate(hosts_count=Count("hosts", distinct=True))
    )
    all_rows = []
    for account in accounts:
        area = account.effective_area
        if area:
            can_view_pwd = can_view_password(request.user, area, account.owner)
        else:
            can_view_pwd = _is_admin_role(request.user)
        all_rows.append(
            {
                "account": account,
                "area": area,
                "equipment_count": account.hosts_count,
                "can_view_password": can_view_pwd,
            }
        )
    areas = sorted({row["area"] for row in all_rows if row["area"]}, key=lambda a: a.name)
    pending_count = sum(1 for row in all_rows if row["account"].category == EmailAccount.Category.UNKNOWN)
    search = request.GET.get("q", "").strip()
    area_id = request.GET.get("area", "").strip()
    status = request.GET.get("status", "").strip()
    category = request.GET.get("category", "").strip()
    rows = all_rows
    if search:
        rows = [row for row in rows if search.lower() in row["account"].email.lower()]
    if area_id:
        rows = [row for row in rows if row["area"] and str(row["area"].id) == area_id]
    if status:
        rows = [row for row in rows if row["account"].status == status]
    if category:
        rows = [row for row in rows if row["account"].category == category]
    rows.sort(key=lambda row: row["account"].email)
    paginator = Paginator(rows, 20)
    page_obj = paginator.get_page(request.GET.get("page"))
    querystring = request.GET.copy()
    querystring.pop("page", None)
    return render(
        request,
        "emails/list.html",
        {
            "page_obj": page_obj,
            "has_any_accounts": bool(all_rows),
            "areas": areas,
            "search": search,
            "selected_area": area_id,
            "selected_status": status,
            "selected_category": category,
            "status_choices": EmailAccount.Status.choices,
            "category_choices": EmailAccount.Category.choices,
            "pending_count": pending_count,
            "querystring": querystring.urlencode(),
            "zimbra_url": settings.ZIMBRA_PORTAL_URL,
            "exchange_url": settings.EXCHANGE_PORTAL_URL,
        },
    )


@login_required
def email_create_view(request):
    personas = Persona.objects.filter(status=Persona.Status.ACTIVE).order_by("full_name")
    if request.method == "POST":
        form = EmailAccountForm(request.POST)
        if form.is_valid():
            area = form.cleaned_data.get("area")
            allowed = can_create(request.user, area) if area else _is_admin_role(request.user)
            if not allowed:
                return HttpResponseForbidden("No tiene permiso para crear correos en esta area.")
            account = _apply_form(EmailAccount(), form.cleaned_data)
            account.full_clean()
            account.save()
            _save_detail(account, form.cleaned_data)
            messages.success(request, "Cuenta de correo creada correctamente.")
            return redirect("emails:list")
    else:
        form = EmailAccountForm()
    return render(request, "emails/form.html", {"form": form, "personas": personas})


@login_required
def email_edit_view(request, pk):
    account = get_object_or_404(EmailAccount, pk=pk)
    current_area = account.effective_area
    allowed = can_edit(request.user, current_area, account.owner) if current_area else _is_admin_role(request.user)
    if not allowed:
        return HttpResponseForbidden("No tiene permiso para editar este correo.")
    personas = Persona.objects.filter(status=Persona.Status.ACTIVE).order_by("full_name")

    if current_area:
        available_hosts = Host.objects.filter(area=current_area).select_related("area").order_by("hostname")
        area_filter_needed = False
    else:
        available_hosts = Host.objects.select_related("area").order_by("hostname")
        area_filter_needed = True
    assigned_ids = set(account.hosts.values_list("id", flat=True))
    host_areas = Area.objects.order_by("name") if area_filter_needed else None

    if request.method == "POST":
        form = EmailAccountForm(request.POST)
        if form.is_valid():
            new_area = form.cleaned_data.get("area")
            allowed = can_edit(request.user, new_area, account.owner) if new_area else _is_admin_role(request.user)
            if not allowed:
                return HttpResponseForbidden("No tiene permiso para editar correos en esta area.")
            account = _apply_form(account, form.cleaned_data)
            account.full_clean()
            account.save()
            _save_detail(account, form.cleaned_data)
            selected_ids = {int(value) for value in request.POST.getlist("hosts")}
            _apply_email_host_assignment(request, account, selected_ids)
            messages.success(request, "Cuenta de correo actualizada correctamente.")
            return redirect("emails:list")
    else:
        initial = {
            "email": account.email,
            "password": account.password,
            "category": account.category,
            "email_type": account.email_type,
            "status": account.status,
            "observations": account.observations,
            "responsible_person": account.responsible_person_id,
        }
        if account.category == EmailAccount.Category.PERSONAL:
            initial["personal_full_name"] = account.owner.full_name if account.owner_id else ""
            initial["area"] = current_area.id if current_area else None
        else:
            initial["area"] = account.area_id
        form = EmailAccountForm(initial=initial)

    return render(
        request,
        "emails/form.html",
        {
            "form": form,
            "account": account,
            "personas": personas,
            "available_hosts": available_hosts,
            "assigned_ids": assigned_ids,
            "area_filter_needed": area_filter_needed,
            "host_areas": host_areas,
        },
    )


@login_required
@require_POST
def reveal_password_view(request, pk):
    account = get_object_or_404(EmailAccount, pk=pk)
    area = account.effective_area
    allowed = can_view_password(request.user, area, account.owner) if area else _is_admin_role(request.user)
    if not allowed:
        return HttpResponseForbidden("No tiene permiso para ver esta contrasena.")
    return JsonResponse({"password": account.password})