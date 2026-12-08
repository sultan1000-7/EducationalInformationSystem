"""Ordinary sequential learning. Adaptive policy is deliberately not implemented here."""
import random
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone
from .models import Attempt, AttemptAnswer, Enrollment

QUESTION_COUNT = 5


def progress(enrollment):
    topics = list(enrollment.course.topics.filter(is_published=True))
    attempts = enrollment.attempts.filter(completed_at__isnull=False).order_by('-completed_at', '-pk')
    latest, passed = {}, set()
    for attempt in attempts:
        latest.setdefault(attempt.topic_id, attempt)
        if attempt.passed:
            passed.add(attempt.topic_id)
    rows, prior_passed = [], True
    for topic in topics:
        done = topic.pk in passed
        rows.append({'topic': topic, 'done': done, 'available': prior_passed or done, 'latest': latest.get(topic.pk)})
        prior_passed = prior_passed and done
    completed = sum(row['done'] for row in rows)
    return {'rows': rows, 'completed': completed, 'total': len(rows),
            'percent': round(100 * completed / len(rows)) if rows else 0,
            'next_topic': next((row['topic'] for row in rows if row['available'] and not row['done']), None)}


def can_study(enrollment, topic):
    return any(row['topic'].pk == topic.pk and row['available'] for row in progress(enrollment)['rows'])


@transaction.atomic
def start_attempt(enrollment, topic):
    enrollment = Enrollment.objects.select_for_update().get(pk=enrollment.pk)
    if not can_study(enrollment, topic):
        raise ValidationError('Сначала завершите предыдущие темы.')
    existing = enrollment.attempts.filter(topic=topic, completed_at__isnull=True).first()
    if existing:
        return existing
    bank = []
    for question in topic.questions.prefetch_related('options'):
        options = [{'text': option.text, 'correct': option.is_correct} for option in question.options.all()]
        if len(options) >= 2 and sum(option['correct'] for option in options) == 1:
            bank.append((question, options))
    if len(bank) < QUESTION_COUNT:
        raise ValidationError('Для этой темы ещё не подготовлено пять корректных заданий.')
    attempt = Attempt.objects.create(enrollment=enrollment, topic=topic, total_count=QUESTION_COUNT)
    answers = []
    for position, (question, options) in enumerate(random.sample(bank, QUESTION_COUNT), 1):
        random.shuffle(options)
        answers.append(AttemptAnswer(attempt=attempt, question=question, position=position,
                       prompt=question.prompt, code=question.code, explanation=question.explanation, options=options))
    AttemptAnswer.objects.bulk_create(answers)
    return attempt


@transaction.atomic
def submit_attempt(attempt, data):
    attempt = Attempt.objects.select_for_update().get(pk=attempt.pk)
    if attempt.completed_at is not None:
        return attempt
    answers = list(attempt.answers.all())
    if len(answers) != attempt.total_count:
        raise ValidationError('Нарушена целостность попытки.')
    for answer in answers:
        values = data.getlist(f'answer_{answer.pk}')
        if len(values) != 1 or not values[0].isascii() or not values[0].isdigit() or len(values[0]) > 6:
            raise ValidationError('Ответьте на каждый вопрос, выбрав один вариант.')
        index = int(values[0])
        if index >= len(answer.options):
            raise ValidationError('Выбран недопустимый вариант ответа.')
        answer.selected_index = index
        answer.is_correct = answer.options[index]['correct']
    score = sum(answer.is_correct for answer in answers)
    completed_at = timezone.now()
    if not Attempt.objects.filter(pk=attempt.pk, completed_at__isnull=True).update(correct_count=score, completed_at=completed_at):
        return Attempt.objects.get(pk=attempt.pk)
    AttemptAnswer.objects.bulk_update(answers, ['selected_index', 'is_correct'])
    attempt.correct_count, attempt.completed_at = score, completed_at
    return attempt
