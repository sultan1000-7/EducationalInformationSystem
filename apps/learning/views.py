from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods, require_POST, require_safe
from apps.accounts.models import UserProfile
from apps.courses.models import Course
from .models import Attempt, Enrollment, Topic
from .services import can_study, progress, start_attempt, submit_attempt


def student_profile(request):
    profile = get_object_or_404(UserProfile, user=request.user)
    if profile.role != UserProfile.Role.STUDENT:
        raise PermissionDenied('Учебные попытки доступны студентам.')
    return profile


def enrollment_for(request, course_id):
    return get_object_or_404(Enrollment.objects.select_related('course'), student=student_profile(request), course_id=course_id)


@login_required
@require_safe
def dashboard(request):
    # Teachers may browse the catalog but cannot create student attempts.
    profile = get_object_or_404(UserProfile, user=request.user)
    enrollments = Enrollment.objects.filter(student=profile).select_related('course') if profile.role == UserProfile.Role.STUDENT else []
    return render(request, 'learning/dashboard.html', {'items': [{'enrollment': e, 'progress': progress(e)} for e in enrollments]})


@login_required
@require_POST
def enroll(request, course_id):
    student = student_profile(request)
    course = get_object_or_404(Course, pk=course_id)
    if not course.topics.filter(is_published=True).exists():
        messages.error(request, 'Курс пока не содержит опубликованных уроков.')
        return redirect('courses:detail', pk=course.pk)
    Enrollment.objects.get_or_create(course=course, student=student)
    return redirect('learning:course', course_id=course.pk)


@login_required
@require_safe
def course(request, course_id):
    enrollment = enrollment_for(request, course_id)
    return render(request, 'learning/course.html', {'enrollment': enrollment, 'progress': progress(enrollment)})


def topic_for(request, course_id, slug):
    enrollment = enrollment_for(request, course_id)
    topic = get_object_or_404(Topic, course_id=course_id, slug=slug, is_published=True)
    if not can_study(enrollment, topic):
        raise PermissionDenied('Сначала завершите предыдущие темы.')
    return enrollment, topic


@login_required
@require_safe
def lesson(request, course_id, slug):
    enrollment, topic = topic_for(request, course_id, slug)
    return render(request, 'learning/lesson.html', {'enrollment': enrollment, 'topic': topic, 'progress': progress(enrollment),
        'history': enrollment.attempts.filter(topic=topic, completed_at__isnull=False)[:5]})


@login_required
@require_POST
def begin_test(request, course_id, slug):
    enrollment, topic = topic_for(request, course_id, slug)
    try:
        attempt = start_attempt(enrollment, topic)
    except ValidationError as error:
        messages.error(request, error.messages[0])
        return redirect('learning:lesson', course_id=course_id, slug=slug)
    return redirect('learning:test', attempt_id=attempt.pk)


def owned_attempt(request, attempt_id):
    return get_object_or_404(Attempt.objects.select_related('topic', 'enrollment__course'), pk=attempt_id, enrollment__student=student_profile(request))


@login_required
@require_http_methods(['GET', 'POST'])
def test(request, attempt_id):
    attempt = owned_attempt(request, attempt_id)
    if attempt.completed_at:
        return redirect('learning:result', attempt_id=attempt.pk)
    if not can_study(attempt.enrollment, attempt.topic):
        raise PermissionDenied('Тема сейчас недоступна.')
    error = None
    if request.method == 'POST':
        try:
            submit_attempt(attempt, request.POST)
        except ValidationError as exc:
            error = exc.messages[0]
        else:
            return redirect('learning:result', attempt_id=attempt.pk)
    # Only public question data is passed to the template, never the answer key.
    questions = []
    for answer in attempt.answers.all():
        chosen = request.POST.get(f'answer_{answer.pk}')
        questions.append({'id': answer.pk, 'position': answer.position, 'prompt': answer.prompt, 'code': answer.code,
            'options': [{'index': i, 'text': option['text'], 'checked': chosen == str(i)} for i, option in enumerate(answer.options)]})
    return render(request, 'learning/test.html', {'attempt': attempt, 'questions': questions, 'error': error}, status=400 if error else 200)


@login_required
@require_safe
def result(request, attempt_id):
    attempt = owned_attempt(request, attempt_id)
    if attempt.completed_at is None:
        return redirect('learning:test', attempt_id=attempt.pk)
    review = []
    for answer in attempt.answers.all():
        review.append({'prompt': answer.prompt, 'code': answer.code, 'correct': answer.is_correct,
            'selected': answer.options[answer.selected_index]['text'], 'expected': next(o['text'] for o in answer.options if o['correct']), 'explanation': answer.explanation})
    history = attempt.enrollment.attempts.filter(topic=attempt.topic, completed_at__isnull=False).order_by('-completed_at', '-pk')
    return render(request, 'learning/result.html', {'attempt': attempt, 'review': review, 'history': history, 'progress': progress(attempt.enrollment)})


@require_safe
def demo(request):
    """Retain old bookmarks, but no longer serve the detached demo."""
    return redirect('courses:list')
