from functools import wraps

from django.http import HttpResponseForbidden


def superadmin_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated or request.user.role != request.user.Role.SUPERADMIN:
            return HttpResponseForbidden("Solo el superadmin puede acceder a esta seccion.")
        return view_func(request, *args, **kwargs)

    return wrapper