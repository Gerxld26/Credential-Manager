from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from apps.accounts.services import can_create, can_edit, can_view_password, visible_email_accounts
from apps.emails.forms import EmailAccountForm
from apps.emails.models import EmailAccount, ExchangeE1Detail, ExchangeE3Detail, PopEmailDetail


def _resolve_area(cleaned_data):
    category = cleaned_data.get("category")
    if category == EmailAccount.Category.GENERIC:
        return cleaned_data.get("area")
    owner = cleaned_data.get("owner")
    if owner:
        assignment = owner.current_assignment
        return assignment.area if assignment else None
    return None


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


@login_required
def email_list_view(request):
    accounts = visible_email_accounts(request.user).select_related("owner", "area", "responsible_person")
    rows = []
    for account in accounts:
        area = account.effective_area
        rows.append(
            {
                "account": account,
                "area": area,
                "equipment_count": account.hosts.count(),
                "can_view_password": bool(area) and can_view_password(request.user, area, account.owner),
            }
        )
    return render(
        request,
        "emails/list.html",
        {"rows": rows, "zimbra_url": settings.ZIMBRA_PORTAL_URL, "exchange_url": settings.EXCHANGE_PORTAL_URL},
    )


@login_required
def email_create_view(request):
    if request.method == "POST":
        form = EmailAccountForm(request.POST)
        if form.is_valid():
            area = _resolve_area(form.cleaned_data)
            if not area or not can_create(request.user, area):
                return HttpResponseForbidden("No tiene permiso para crear correos en esta area.")
            account = form.save()
            _save_detail(account, form.cleaned_data)
            messages.success(request, "Cuenta de correo creada correctamente.")
            return redirect("emails:list")
    else:
        form = EmailAccountForm()
    return render(request, "emails/form.html", {"form": form})


@login_required
def email_edit_view(request, pk):
    account = get_object_or_404(EmailAccount, pk=pk)
    area = account.effective_area
    if not area or not can_edit(request.user, area, account.owner):
        return HttpResponseForbidden("No tiene permiso para editar este correo.")
    if request.method == "POST":
        form = EmailAccountForm(request.POST, instance=account)
        if form.is_valid():
            new_area = _resolve_area(form.cleaned_data)
            if not new_area or not can_edit(request.user, new_area, form.cleaned_data.get("owner")):
                return HttpResponseForbidden("No tiene permiso para editar correos en esta area.")
            account = form.save()
            _save_detail(account, form.cleaned_data)
            messages.success(request, "Cuenta de correo actualizada correctamente.")
            return redirect("emails:list")
    else:
        form = EmailAccountForm(instance=account)
    return render(request, "emails/form.html", {"form": form, "account": account})


@login_required
@require_POST
def reveal_password_view(request, pk):
    account = get_object_or_404(EmailAccount, pk=pk)
    area = account.effective_area
    if not area or not can_view_password(request.user, area, account.owner):
        return HttpResponseForbidden("No tiene permiso para ver esta contrasena.")
    return JsonResponse({"password": account.password})