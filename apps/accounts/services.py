from django.db import models

from apps.accounts.models import AreaPermission, Usuario
from apps.emails.models import EmailAccount
from apps.equipment.models import Host
from apps.licenses.models import License
from apps.organization.models import Area


def _is_own_credential(user, owner):
    return owner is not None and user.person_id is not None and user.person_id == owner.id


def _owner_is_superadmin(owner):
    if owner is None:
        return False
    return owner.system_accounts.filter(role=Usuario.Role.SUPERADMIN).exists()


def _area_and_ancestors(area):
    areas = [area]
    current = area
    while current.parent_id:
        current = current.parent
        areas.append(current)
    return areas


def _area_permission_flags(user, area):
    areas = _area_and_ancestors(area)
    permissions = AreaPermission.objects.filter(user=user, area__in=areas)
    return {
        "can_view_metadata": any(p.can_view_metadata for p in permissions),
        "can_view_password": any(p.can_view_password for p in permissions),
        "can_create": any(p.can_create for p in permissions),
        "can_edit": any(p.can_edit for p in permissions),
    }


def _expand_with_descendants(areas):
    result = set(areas)
    frontier = list(areas)
    while frontier:
        children = list(Area.objects.filter(parent__in=frontier).exclude(id__in=[a.id for a in result]))
        if not children:
            break
        result.update(children)
        frontier = children
    return result


def _blocked_by_self_or_superadmin_rule(user, area, owner):
    if user.role == Usuario.Role.SUPERADMIN:
        return False
    if _is_own_credential(user, owner) and not user.can_view_own_credentials:
        return True
    if user.role == Usuario.Role.ADMIN and (area.is_it_support_area or _owner_is_superadmin(owner)):
        return True
    return False


def can_view_metadata(user, area, owner=None):
    if _blocked_by_self_or_superadmin_rule(user, area, owner):
        return False
    if user.role == Usuario.Role.SUPERADMIN or user.role == Usuario.Role.ADMIN:
        return True
    if user.has_all_areas_access:
        return True
    return _area_permission_flags(user, area)["can_view_metadata"]


def can_view_password(user, area, owner=None):
    if _blocked_by_self_or_superadmin_rule(user, area, owner):
        return False
    if user.role == Usuario.Role.SUPERADMIN or user.role == Usuario.Role.ADMIN:
        return True
    if user.can_view_passwords_globally and user.has_all_areas_access:
        return True
    return _area_permission_flags(user, area)["can_view_password"]


def can_edit(user, area, owner=None):
    if _blocked_by_self_or_superadmin_rule(user, area, owner):
        return False
    if user.role == Usuario.Role.SUPERADMIN or user.role == Usuario.Role.ADMIN:
        return True
    return _area_permission_flags(user, area)["can_edit"]


def can_create(user, area):
    if user.role == Usuario.Role.SUPERADMIN:
        return True
    if user.role == Usuario.Role.ADMIN:
        return not area.is_it_support_area
    return _area_permission_flags(user, area)["can_create"]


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
    allowed_areas = _expand_with_descendants(allowed_areas)
    return EmailAccount.objects.for_areas(allowed_areas)


def visible_licenses(user):
    if user.role == Usuario.Role.SUPERADMIN:
        return License.objects.all()
    if user.role == Usuario.Role.ADMIN:
        return License.objects.exclude(area__is_it_support_area=True)
    if user.has_all_areas_access:
        return License.objects.all()
    allowed_areas = Area.objects.filter(user_permissions__user=user, user_permissions__can_view_metadata=True)
    allowed_areas = _expand_with_descendants(allowed_areas)
    return License.objects.filter(area__in=allowed_areas)


def visible_hosts(user):
    if user.role == Usuario.Role.SUPERADMIN:
        return Host.objects.all()
    if user.role == Usuario.Role.ADMIN:
        return Host.objects.exclude(area__is_it_support_area=True)
    if user.has_all_areas_access:
        return Host.objects.all()
    allowed_areas = Area.objects.filter(user_permissions__user=user, user_permissions__can_view_metadata=True)
    allowed_areas = _expand_with_descendants(allowed_areas)
    return Host.objects.filter(area__in=allowed_areas)