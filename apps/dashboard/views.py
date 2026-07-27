from datetime import timedelta

from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.utils import timezone

from apps.audit.services import recent_movements
from apps.emails.models import EmailAccount
from apps.equipment.models import Host
from apps.licenses.models import License


@login_required
def dashboard_view(request):
    today = timezone.now().date()
    context = {
        "total_pop": EmailAccount.objects.filter(email_type=EmailAccount.EmailType.POP).count(),
        "total_exchange_e1": EmailAccount.objects.filter(email_type=EmailAccount.EmailType.EXCHANGE_E1).count(),
        "total_exchange_e3": EmailAccount.objects.filter(email_type=EmailAccount.EmailType.EXCHANGE_E3).count(),
        "total_licenses": License.objects.count(),
        "total_hosts": Host.objects.count(),
        "inactive_emails": EmailAccount.objects.filter(status=EmailAccount.Status.INACTIVE).count(),
        "expiring_licenses": License.objects.filter(
            status=License.Status.ACTIVE,
            expiration_date__gte=today,
            expiration_date__lte=today + timedelta(days=30),
        ).order_by("expiration_date"),
        "recent_movements": recent_movements(10),
    }
    return render(request, "dashboard/index.html", context)