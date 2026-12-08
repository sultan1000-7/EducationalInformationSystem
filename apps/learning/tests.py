from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse
from apps.accounts.models import UserProfile
from apps.courses.models import Course
from .models import Attempt, Enrollment, Topic, Question, AnswerOption
from .python_curriculum import CURRICULUM
from .services import progress


class LearningTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.student = get_user_model().objects.create_user(username='learner')
        cls.other = get_user_model().objects.create_user(username='other')
        cls.teacher = get_user_model().objects.create_user(username='author')
        UserProfile.objects.filter(user=cls.teacher).update(role='teacher')
        cls.course = Course.objects.create(title='Test course', description='Content', teacher=UserProfile.objects.get(user=cls.teacher))
        cls.topics = []
        for position in (1, 2):
            topic = Topic.objects.create(course=cls.course, slug=f'topic-{position}', title=f'Topic {position}', position=position, summary='Summary', content=[{'kind': 'paragraph', 'text': 'Lesson'}], is_published=True)
            cls.topics.append(topic)
            for i in range(8):
                question = Question.objects.create(topic=topic, key=f'q{i}', prompt=f'Question {i}', explanation='Reason')
                AnswerOption.objects.create(question=question, text='Yes', is_correct=True)
                AnswerOption.objects.create(question=question, text='No')

    def setUp(self):
        self.client.force_login(self.student)
        self.enroll_url = reverse('learning:enroll', args=[self.course.pk])
        self.course_url = reverse('learning:course', args=[self.course.pk])
        self.lesson_url = reverse('learning:lesson', args=[self.course.pk, self.topics[0].slug])
        self.second_url = reverse('learning:lesson', args=[self.course.pk, self.topics[1].slug])
        self.begin_url = reverse('learning:begin_test', args=[self.course.pk, self.topics[0].slug])

    def enroll(self):
        self.client.post(self.enroll_url)
        return Enrollment.objects.get(student__user=self.student, course=self.course)

    def start(self):
        self.enroll()
        self.client.post(self.begin_url)
        return Attempt.objects.get(enrollment__student__user=self.student, completed_at__isnull=True)

    def data(self, attempt, correct_count=5):
        return {f'answer_{answer.pk}': str(next(i for i, option in enumerate(answer.options) if option['correct'] == (pos < correct_count))) for pos, answer in enumerate(attempt.answers.all())}

    def test_guest_requires_login(self):
        self.client.logout()
        self.assertEqual(self.client.post(self.enroll_url).status_code, 302)
        self.assertEqual(self.client.get(self.course_url).status_code, 302)

    def test_enrollment_post_only_and_idempotent(self):
        self.assertEqual(self.client.get(self.enroll_url).status_code, 405)
        self.enroll()
        self.enroll()
        self.assertEqual(Enrollment.objects.count(), 1)

    def test_teacher_cannot_enroll(self):
        self.client.force_login(self.teacher)
        self.assertEqual(self.client.post(self.enroll_url).status_code, 403)

    def test_requires_enrollment(self):
        self.assertEqual(self.client.get(self.lesson_url).status_code, 404)

    def test_locked_topic(self):
        self.enroll()
        self.assertEqual(self.client.get(self.second_url).status_code, 403)
        self.assertEqual(self.client.post(reverse('learning:begin_test', args=[self.course.pk, self.topics[1].slug])).status_code, 403)

    def test_draft_topic_hidden(self):
        self.enroll()
        self.topics[0].is_published = False
        self.topics[0].save()
        self.assertEqual(self.client.get(self.lesson_url).status_code, 404)

    def test_attempt_has_five_stable_questions(self):
        attempt = self.start()
        self.assertEqual(attempt.answers.count(), 5)
        self.client.post(self.begin_url)
        self.assertEqual(Attempt.objects.count(), 1)
        response = self.client.get(reverse('learning:test', args=[attempt.pk]))
        self.assertEqual(response.status_code, 200)
        for question in response.context['questions']:
            self.assertNotIn('explanation', question)
            for option in question['options']:
                self.assertNotIn('correct', option)

    def test_incomplete_or_forged_answers(self):
        attempt = self.start()
        url = reverse('learning:test', args=[attempt.pk])
        self.assertEqual(self.client.post(url, {'correct_count': 5}).status_code, 400)
        data = self.data(attempt)
        data[next(iter(data))] = '999'
        self.assertEqual(self.client.post(url, data).status_code, 400)
        attempt.refresh_from_db()
        self.assertIsNone(attempt.completed_at)

    def test_failed_attempt_does_not_unlock(self):
        attempt = self.start()
        self.client.post(reverse('learning:test', args=[attempt.pk]), self.data(attempt, 3))
        attempt.refresh_from_db()
        self.assertEqual(attempt.percent, 60)
        self.assertFalse(attempt.passed)
        self.assertEqual(self.client.get(self.second_url).status_code, 403)
        self.assertEqual(progress(attempt.enrollment)['completed'], 0)

    def test_pass_unlocks_and_progress_persists(self):
        attempt = self.start()
        url = reverse('learning:test', args=[attempt.pk])
        response = self.client.post(url, {**self.data(attempt, 4), 'correct_count': 0})
        self.assertRedirects(response, reverse('learning:result', args=[attempt.pk]))
        attempt.refresh_from_db()
        self.assertEqual(attempt.percent, 80)
        self.assertTrue(attempt.passed)
        self.client.logout()
        self.client.force_login(self.student)
        self.assertEqual(self.client.get(self.second_url).status_code, 200)
        self.assertEqual(progress(attempt.enrollment)['percent'], 50)

    def test_repeated_submission_and_retake(self):
        attempt = self.start()
        url = reverse('learning:test', args=[attempt.pk])
        self.client.post(url, self.data(attempt, 5))
        self.client.post(url, self.data(attempt, 0))
        attempt.refresh_from_db()
        self.assertEqual(attempt.correct_count, 5)
        self.client.post(self.begin_url)
        retry = Attempt.objects.get(completed_at__isnull=True)
        self.client.post(reverse('learning:test', args=[retry.pk]), self.data(retry, 0))
        self.assertEqual(progress(attempt.enrollment)['completed'], 1)

    def test_other_student_cannot_read_or_submit_attempt(self):
        attempt = self.start()
        self.client.force_login(self.other)
        url = reverse('learning:test', args=[attempt.pk])
        self.assertEqual(self.client.get(url).status_code, 404)
        self.assertEqual(self.client.post(url, self.data(attempt)).status_code, 404)
        self.assertEqual(self.client.get(reverse('learning:result', args=[attempt.pk])).status_code, 404)

    def test_seed_course_and_repeat(self):
        call_command('seed_python_course', teacher='author')
        course = Course.objects.get(title='Python с нуля: основы программирования')
        self.assertEqual(course.topics.count(), 13)
        self.assertEqual(Question.objects.filter(topic__course=course).count(), 104)
        self.assertEqual(AnswerOption.objects.filter(question__topic__course=course, is_correct=True).count(), 104)
        call_command('seed_python_course', teacher='author')
        self.assertEqual(Course.objects.filter(title=course.title).count(), 1)

    def test_complete_real_course(self):
        call_command('seed_python_course', teacher='author')
        course = Course.objects.get(title='Python с нуля: основы программирования')
        self.client.post(reverse('learning:enroll', args=[course.pk]))
        enrollment = Enrollment.objects.get(course=course, student__user=self.student)
        for topic in course.topics.all():
            self.assertEqual(self.client.get(reverse('learning:lesson', args=[course.pk, topic.slug])).status_code, 200)
            self.client.post(reverse('learning:begin_test', args=[course.pk, topic.slug]))
            attempt = enrollment.attempts.get(topic=topic, completed_at__isnull=True)
            self.client.post(reverse('learning:test', args=[attempt.pk]), self.data(attempt))
        self.assertEqual(progress(enrollment)['percent'], 100)
        self.assertEqual(enrollment.attempts.count(), len(CURRICULUM))
