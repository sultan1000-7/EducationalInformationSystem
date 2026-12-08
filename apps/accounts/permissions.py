from functools import wraps
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from .models import UserProfile


def teacher_required(view):
    @login_required
    @wraps(view)
    def wrapped(request, *args, **kwargs):
        if not UserProfile.objects.filter(user=request.user, role=UserProfile.Role.TEACHER).exists():
            raise PermissionDenied('Создавать курсы могут только преподаватели.')
        return view(request, *args, **kwargs)
    return wrapped
