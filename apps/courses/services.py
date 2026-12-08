from django.core.exceptions import PermissionDenied
from django.db import transaction
from apps.accounts.models import UserProfile


@transaction.atomic
def create_course(form, *, teacher):
    if not UserProfile.objects.filter(pk=teacher.pk, role=UserProfile.Role.TEACHER).exists():
        raise PermissionDenied('Требуется роль преподавателя.')
    course = form.save(commit=False)
    course.teacher = teacher
    course.save()
    form.save_m2m()
    return course
