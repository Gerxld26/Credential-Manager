from django.db.models import Q
from django.core.management.base import BaseCommand
from simple_history.utils import bulk_create_with_history, bulk_update_with_history

from apps.emails.models import EmailAccount, PopEmailDetail


class Command(BaseCommand):
    help = "Marca como POP los correos importados sin tipo definido y crea su detalle POP por defecto"

    def handle(self, *args, **options):
        pending = EmailAccount.objects.filter(category=EmailAccount.Category.UNKNOWN).filter(
            Q(email_type="") | Q(email_type__isnull=True)
        )
        accounts = list(pending)
        count = len(accounts)

        if count == 0:
            self.stdout.write("No hay correos pendientes sin tipo definido.")
            return

        for account in accounts:
            account.email_type = EmailAccount.EmailType.POP

        bulk_update_with_history(accounts, EmailAccount, ["email_type"])

        existing_detail_ids = set(
            PopEmailDetail.objects.filter(email_account__in=accounts).values_list("email_account_id", flat=True)
        )
        details = [
            PopEmailDetail(email_account=account, capacity_mb=200, sharepoint_enabled=False)
            for account in accounts
            if account.id not in existing_detail_ids
        ]
        bulk_create_with_history(details, PopEmailDetail)

        self.stdout.write(self.style.SUCCESS(f"Correos actualizados a POP: {count}"))
        self.stdout.write(self.style.SUCCESS(f"Detalles POP creados: {len(details)}"))