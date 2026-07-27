import csv
import os

from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.core.validators import validate_email

from apps.emails.models import EmailAccount


class Command(BaseCommand):
    help = "Importa correos y contrasenas desde un CSV a EmailAccount con categoria Sin clasificar"

    def add_arguments(self, parser):
        parser.add_argument("csv_path", type=str)
        parser.add_argument(
            "--report",
            type=str,
            default="import_emails_report.csv",
            help="Ruta del archivo de reporte de filas omitidas",
        )

    def handle(self, *args, **options):
        csv_path = options["csv_path"]
        report_path = options["report"]

        if not os.path.exists(csv_path):
            raise CommandError(f"No se encontro el archivo: {csv_path}")

        with open(csv_path, newline="", encoding="utf-8-sig") as raw_file:
            sample = raw_file.read(4096)
            raw_file.seek(0)
            try:
                dialect = csv.Sniffer().sniff(sample, delimiters=",;")
            except csv.Error:
                dialect = csv.excel
            reader = csv.DictReader(raw_file, dialect=dialect)
            fieldnames = [name.strip().lower() for name in (reader.fieldnames or [])]
            reader.fieldnames = fieldnames

            if "correo" not in fieldnames or "contrasena" not in fieldnames:
                raise CommandError(
                    f"El CSV debe tener columnas 'correo' y 'contrasena'. Encontradas: {fieldnames}"
                )

            seen_in_file = set()
            created = 0
            skipped = []

            for line_number, row in enumerate(reader, start=2):
                email = (row.get("correo") or "").strip().lower()
                password = (row.get("contrasena") or "").strip()

                if not email or not password:
                    skipped.append((line_number, email, "vacio"))
                    continue

                try:
                    validate_email(email)
                except ValidationError:
                    skipped.append((line_number, email, "correo_invalido"))
                    continue

                if email in seen_in_file:
                    skipped.append((line_number, email, "duplicado_en_archivo"))
                    continue
                seen_in_file.add(email)

                if EmailAccount.objects.filter(email__iexact=email).exists():
                    skipped.append((line_number, email, "ya_existe_en_sistema"))
                    continue

                account = EmailAccount(
                    email=email,
                    password=password,
                    category=EmailAccount.Category.UNKNOWN,
                    status=EmailAccount.Status.ACTIVE,
                )
                try:
                    account.full_clean()
                    account.save()
                    created += 1
                except ValidationError as error:
                    skipped.append((line_number, email, f"error_validacion: {error}"))

        with open(report_path, "w", newline="", encoding="utf-8") as report_file:
            writer = csv.writer(report_file)
            writer.writerow(["fila", "correo", "motivo"])
            writer.writerows(skipped)

        self.stdout.write(self.style.SUCCESS(f"Correos creados: {created}"))
        self.stdout.write(self.style.WARNING(f"Correos omitidos: {len(skipped)}"))
        self.stdout.write(f"Reporte detallado de omitidos guardado en: {report_path}")