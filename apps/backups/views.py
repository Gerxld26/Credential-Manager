from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import get_object_or_404, render

from apps.accounts.services import can_view_metadata
from apps.emails.models import EmailAccount


@login_required
def backup_list_view(request, pk):
    account = get_object_or_404(EmailAccount, pk=pk)
    area = account.effective_area
    if not area or not can_view_metadata(request.user, area, account.owner):
        raise Http404
    return render(
        request,
        "backups/list.html",
        {"account": account, "backups": account.backups.all(), "nas_panel_url": settings.NAS_PANEL_URL},
    )