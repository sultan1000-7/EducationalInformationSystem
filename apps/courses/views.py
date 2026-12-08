from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods, require_safe
from apps.accounts.permissions import teacher_required
from .forms import CourseForm
from .models import Course
from .services import create_course


def catalog_queryset():
    return Course.objects.select_related('teacher__user').prefetch_related('categories')


@require_safe
def course_list(request):
    return render(request, 'courses/list.html', {'courses': catalog_queryset()})


@require_safe
def course_detail(request, pk):
    return render(request, 'courses/detail.html', {'course': get_object_or_404(catalog_queryset(), pk=pk)})


@teacher_required
@require_http_methods(['GET', 'POST'])
def course_create(request):
    form = CourseForm(request.POST if request.method == 'POST' else None, request.FILES if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        course = create_course(form, teacher=request.user.profile)
        messages.success(request, 'Курс создан.')
        return redirect('courses:detail', pk=course.pk)
    return render(request, 'courses/create.html', {'form': form})
