from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied


def student_required(view_func):

    @login_required
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):

        user = request.user

        if (
            not user.is_active
            or user.is_staff
            or user.is_superuser
        ):
            raise PermissionDenied(
                "Student access is required."
            )

        return view_func(request, *args, **kwargs)

    return wrapper


def admin_required(view_func):

    @login_required
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):

        user = request.user

        if not user.is_active or not user.is_staff:
            raise PermissionDenied(
                "Administrator access is required."
            )

        return view_func(request, *args, **kwargs)

    return wrapper