from apps.accounts.models import AreaPermission, Usuario
from apps.emails.models import EmailAccount
from apps.equipment.models import Host, HostLicenseAssignment
from apps.licenses.models import License
from apps.organization.models import Area, AreaAssignment, Persona, Sede

TRACKED_MODELS = [
    Sede,
    Area,
    Persona,
    AreaAssignment,
    Usuario,
    AreaPermission,
    EmailAccount,
    License,
    Host,
    HostLicenseAssignment,
]


def recent_movements(limit=10):
    records = []
    for model in TRACKED_MODELS:
        records.extend(model.history.all().order_by("-history_date")[:limit])
    records.sort(key=lambda record: record.history_date, reverse=True)
    return records[:limit]