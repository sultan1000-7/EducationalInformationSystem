from django.contrib import messages
from django.db.models import Count, Q
from apps.learning.models import Enrollment
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods, require_safe
from apps.accounts.permissions import teacher_required
from .forms import CourseForm
from .models import Course
from .services import create_course


def catalog_queryset():
    return Course.objects.select_related('teacher__user').prefetch_related('categories').annotate(topic_count=Count('topics', filter=Q(topics__is_published=True), distinct=True))


@require_safe
def course_list(request):
    return render(request, 'courses/list.html', {'courses': catalog_queryset()})


@require_safe
def course_detail(request, pk):
    course = get_object_or_404(catalog_queryset(), pk=pk)
    enrolled = request.user.is_authenticated and Enrollment.objects.filter(course=course, student__user=request.user).exists()
    return render(request, 'courses/detail.html', {'course': course, 'enrolled': enrolled, 'topics': course.topics.filter(is_published=True)})


@teacher_required
@require_http_methods(['GET', 'POST'])
def course_create(request):
    form = CourseForm(request.POST if request.method == 'POST' else None, request.FILES if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        course = create_course(form, teacher=request.user.profile)
        messages.success(request, 'Курс создан.')
        return redirect('courses:detail', pk=course.pk)
    return render(request, 'courses/create.html', {'form': form})
