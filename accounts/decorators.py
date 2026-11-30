from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied


def student_required(view_func):

    @login_required
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):

        if request.user.is_staff or request.user.is_superuser:
            raise PermissionDenied(
                "This feature is only available to students."
            )

        return view_func(request, *args, **kwargs)

    return wrapper


def admin_required(view_func):

    @login_required
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):

        if not request.user.is_staff:
            raise PermissionDenied(
                "Administrator access is required."
            )

        return view_func(request, *args, **kwargs)

    return wrapper