import csv
from pathlib import Path

from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.equipment.models import Host, HostLicenseAssignment
from apps.licenses.models import License, LicenseProduct
from apps.organization.models import Area


class Command(BaseCommand):
    help = "Importa licencias y equipos desde un CSV (columnas: area, producto, correo_licencia, contrasena, hosts)."

    def add_arguments(self, parser):
        parser.add_argument(
            "--file",
            default="imports/licencias.csv",
            help="Ruta del CSV a importar (por defecto imports/licencias.csv)",
        )

    def handle(self, *args, **options):
        path = Path(options["file"])
        if not path.exists():
            self.stderr.write(self.style.ERROR(f"No se encontro el archivo: {path}"))
            return

        with path.open("r", encoding="utf-8-sig", newline="") as raw_file:
            sample = raw_file.read(2048)
            raw_file.seek(0)
            try:
                dialect = csv.Sniffer().sniff(sample, delimiters=",;")
            except csv.Error:
                dialect = csv.excel
            reader = csv.DictReader(raw_file, dialect=dialect)
            rows = list(reader)

        licenses_created = 0
        licenses_skipped = 0
        hosts_created = 0
        hosts_linked = 0
        errors = []
        today = timezone.now().date()

        for index, row in enumerate(rows, start=2):
            area_name = (row.get("area") or "").strip()
            product_name = (row.get("producto") or "").strip()
            licensed_email = (row.get("correo_licencia") or "").strip().lower()
            password = (row.get("contrasena") or "").strip()
            hosts_raw = (row.get("hosts") or "").strip()

            if not licensed_email:
                errors.append(f"Fila {index}: sin correo_licencia, omitida.")
                continue

            area = Area.objects.filter(name__iexact=area_name).first()
            if not area:
                errors.append(f"Fila {index}: el area '{area_name}' no existe en el sistema, omitida.")
                continue

            product = None
            if product_name:
                product = LicenseProduct.objects.filter(name__iexact=product_name).first()
                if not product:
                    product = LicenseProduct.objects.create(name=product_name)

            license_obj = License.objects.filter(licensed_email__iexact=licensed_email).first()
            if license_obj:
                licenses_skipped += 1
            else:
                if not password:
                    errors.append(f"Fila {index}: {licensed_email} sin contrasena, omitida.")
                    continue
                license_obj = License.objects.create(
                    product=product,
                    area=area,
                    licensed_email=licensed_email,
                    password=password,
                    status=License.Status.ACTIVE,
                )
                licenses_created += 1

            if not hosts_raw:
                continue

            hostnames = [h.strip() for h in hosts_raw.replace(";", ",").split(",") if h.strip()]
            for hostname in hostnames:
                host, created = Host.objects.get_or_create(
                    hostname=hostname,
                    defaults={"area": area, "status": Host.Status.ACTIVE},
                )
                if created:
                    hosts_created += 1

                if host.current_license_id == license_obj.id:
                    continue

                host.current_license = license_obj
                host.save()
                HostLicenseAssignment.objects.create(host=host, license=license_obj, start_date=today)
                hosts_linked += 1

        self.stdout.write(self.style.SUCCESS(
            f"Licencias creadas: {licenses_created} | Licencias ya existentes (omitidas): {licenses_skipped}"
        ))
        self.stdout.write(self.style.SUCCESS(
            f"Equipos nuevos creados: {hosts_created} | Vinculos equipo-licencia nuevos: {hosts_linked}"
        ))
        if errors:
            self.stdout.write(self.style.WARNING(f"{len(errors)} filas con observaciones:"))
            for error in errors:
                self.stdout.write(f"  - {error}")