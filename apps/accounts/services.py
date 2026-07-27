from apps.accounts.models import AreaPermission, Usuario
from apps.organization.models import Area, Persona
from apps.emails.models import EmailAccount
from apps.equipment.models import Host
from apps.licenses.models import License

def _is_own_credential(user: Usuario, owner: Persona | None) -> bool:
    return owner is not None and user.person_id is not None and user.person_id == owner.id


def _owner_is_superadmin(owner: Persona | None) -> bool:
    if owner is None:
        return False
    return owner.system_accounts.filter(role=Usuario.Role.SUPERADMIN).exists()


def _area_permission(user: Usuario, area: Area) -> AreaPermission | None:
    return AreaPermission.objects.filter(user=user, area=area).first()


def _blocked_by_self_or_superadmin_rule(user: Usuario, area: Area, owner: Persona | None) -> bool:
    if user.role == Usuario.Role.SUPERADMIN:
        return False
    if _is_own_credential(user, owner) and not user.can_view_own_credentials:
        return True
    if user.role == Usuario.Role.ADMIN and (area.is_it_support_area or _owner_is_superadmin(owner)):
        return True
    return False


def can_view_metadata(user: Usuario, area: Area, owner: Persona | None = None) -> bool:
    if _blocked_by_self_or_superadmin_rule(user, area, owner):
        return False
    if user.role == Usuario.Role.SUPERADMIN or user.role == Usuario.Role.ADMIN:
        return True
    if user.has_all_areas_access:
        return True
    permission = _area_permission(user, area)
    return bool(permission and permission.can_view_metadata)


def can_view_password(user: Usuario, area: Area, owner: Persona | None = None) -> bool:
    if _blocked_by_self_or_superadmin_rule(user, area, owner):
        return False
    if user.role == Usuario.Role.SUPERADMIN or user.role == Usuario.Role.ADMIN:
        return True
    if user.can_view_passwords_globally and user.has_all_areas_access:
        return True
    permission = _area_permission(user, area)
    return bool(permission and permission.can_view_password)


def can_edit(user: Usuario, area: Area, owner: Persona | None = None) -> bool:
    if _blocked_by_self_or_superadmin_rule(user, area, owner):
        return False
    if user.role == Usuario.Role.SUPERADMIN or user.role == Usuario.Role.ADMIN:
        return True
    permission = _area_permission(user, area)
    return bool(permission and permission.can_edit)


def can_create(user: Usuario, area: Area) -> bool:
    if user.role == Usuario.Role.SUPERADMIN:
        return True
    if user.role == Usuario.Role.ADMIN:
        return not area.is_it_support_area
    permission = _area_permission(user, area)
    return bool(permission and permission.can_create)

def visible_email_accounts(user):
    if user.role == Usuario.Role.SUPERADMIN:
        return EmailAccount.objects.all()

    if user.role == Usuario.Role.ADMIN:
        return EmailAccount.objects.exclude(
            models.Q(area__is_it_support_area=True)
            | models.Q(owner__system_accounts__role=Usuario.Role.SUPERADMIN)
        )

    if user.has_all_areas_access:
        return EmailAccount.objects.all()

    allowed_areas = Area.objects.filter(
        user_permissions__user=user, user_permissions__can_view_metadata=True
    )
    return EmailAccount.objects.for_areas(allowed_areas)

def visible_licenses(user):
    if user.role == Usuario.Role.SUPERADMIN:
        return License.objects.all()
    if user.role == Usuario.Role.ADMIN:
        return License.objects.exclude(area__is_it_support_area=True)
    if user.has_all_areas_access:
        return License.objects.all()
    allowed_areas = Area.objects.filter(user_permissions__user=user, user_permissions__can_view_metadata=True)
    return License.objects.filter(area__in=allowed_areas)


def visible_hosts(user):
    if user.role == Usuario.Role.SUPERADMIN:
        return Host.objects.all()
    if user.role == Usuario.Role.ADMIN:
        return Host.objects.exclude(area__is_it_support_area=True)
    if user.has_all_areas_access:
        return Host.objects.all()
    allowed_areas = Area.objects.filter(user_permissions__user=user, user_permissions__can_view_metadata=True)
    return Host.objects.filter(area__in=allowed_areas)