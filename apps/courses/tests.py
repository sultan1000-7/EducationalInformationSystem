from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from apps.accounts.models import UserProfile
from .models import Category, Course

User = get_user_model()


class CourseTests(TestCase):
    def setUp(self):
        self.student = User.objects.create_user(username='student')
        self.teacher = User.objects.create_user(username='teacher')
        UserProfile.objects.filter(user=self.teacher).update(role='teacher')
        self.category = Category.objects.create(name='Программирование')
        self.url = reverse('courses:create')
        self.data = {'title': 'Python', 'description': 'Основы языка', 'categories': [self.category.pk]}

    def test_guest_cannot_create_course(self):
        self.assertEqual(self.client.get(self.url).status_code, 302)
        self.assertEqual(self.client.post(self.url, self.data).status_code, 302)
        self.assertFalse(Course.objects.exists())

    def test_student_cannot_create_course_even_with_forged_data(self):
        self.client.force_login(self.student)
        self.assertEqual(self.client.get(self.url).status_code, 403)
        self.assertEqual(self.client.post(self.url, {**self.data, 'teacher': self.teacher.profile.pk}).status_code, 403)
        self.assertFalse(Course.objects.exists())

    def test_teacher_creates_course_with_category(self):
        self.client.force_login(self.teacher)
        response = self.client.post(self.url, {**self.data, 'teacher': self.student.profile.pk})
        course = Course.objects.get()
        self.assertRedirects(response, reverse('courses:detail', args=[course.pk]))
        self.assertEqual(course.teacher_id, self.teacher.profile.pk)
        self.assertEqual(list(course.categories.all()), [self.category])

    def test_invalid_category_rejected(self):
        self.client.force_login(self.teacher)
        response = self.client.post(self.url, {**self.data, 'categories': [999999]})
        self.assertContains(response, 'errorlist')
        self.assertFalse(Course.objects.exists())

    def test_blank_title_rejected(self):
        self.client.force_login(self.teacher)
        self.client.post(self.url, {**self.data, 'title': '   '})
        self.assertFalse(Course.objects.exists())

    def test_catalog_and_detail(self):
        course = Course.objects.create(title='Python', description='Материал', teacher=self.teacher.profile)
        course.categories.add(self.category)
        self.assertContains(self.client.get(reverse('courses:list')), course.title)
        self.assertContains(self.client.get(reverse('courses:detail', args=[course.pk])), self.category.name)
        self.assertEqual(self.client.get(reverse('courses:detail', args=[999999])).status_code, 404)
