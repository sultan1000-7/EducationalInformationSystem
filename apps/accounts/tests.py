from datetime import timedelta
from io import BytesIO
from tempfile import TemporaryDirectory
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import IntegrityError, transaction
from django.test import Client, TestCase, override_settings
from django.urls import reverse
from django.utils import timezone
from PIL import Image
from .models import UserProfile

User = get_user_model()


class AccountTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='existing_student', password='Test-Password-412!')

    def test_profile_created_for_new_user(self):
        self.assertEqual(self.user.profile.role, UserProfile.Role.STUDENT)

    def test_registration_creates_student_even_with_forged_role(self):
        response = self.client.post(reverse('accounts:register'), {
            'username': 'freshstudent', 'email': 'fresh@example.com', 'password1': 'Str0ng-Pass-482#',
            'password2': 'Str0ng-Pass-482#', 'role': 'teacher',
        })
        self.assertRedirects(response, reverse('courses:list'))
        user = User.objects.get(username='freshstudent')
        self.assertEqual(user.profile.role, UserProfile.Role.STUDENT)
        self.assertTrue(user.check_password('Str0ng-Pass-482#'))

    def test_registration_rejects_empty_post_and_weak_password(self):
        self.assertEqual(self.client.post(reverse('accounts:register'), {}).status_code, 200)
        response = self.client.post(reverse('accounts:register'), {'username': 'weak', 'email': 'invalid', 'password1': '123', 'password2': '123'})
        self.assertContains(response, 'errorlist')
        self.assertFalse(User.objects.filter(username='weak').exists())

    def test_duplicate_email_is_rejected(self):
        self.user.email = 'existing@example.com'
        self.user.save(update_fields=['email'])
        response = self.client.post(reverse('accounts:register'), {'username': 'duplicate', 'email': 'EXISTING@example.com', 'password1': 'Str0ng-Pass-482#', 'password2': 'Str0ng-Pass-482#'})
        self.assertContains(response, 'errorlist')
        self.assertFalse(User.objects.filter(username='duplicate').exists())

    def test_login_and_logout(self):
        response = self.client.post(reverse('accounts:login'), {'username': self.user.username, 'password': 'Test-Password-412!'})
        self.assertRedirects(response, reverse('courses:list'))
        self.assertEqual(self.client.get(reverse('accounts:logout')).status_code, 405)
        self.assertRedirects(self.client.post(reverse('accounts:logout')), reverse('core:home'))
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_login_required_for_profile(self):
        self.assertRedirects(self.client.get(reverse('accounts:profile')), reverse('accounts:login') + '?next=' + reverse('accounts:profile'))

    def test_profile_cannot_change_role(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse('accounts:profile'), {'first_name': 'Иван', 'last_name': 'Иванов', 'role': 'teacher', 'middle_name': 'Иванович'})
        self.assertRedirects(response, reverse('accounts:profile'))
        self.user.refresh_from_db()
        self.assertEqual(self.user.first_name, 'Иван')
        self.assertEqual(self.user.profile.middle_name, 'Иванович')
        self.assertEqual(self.user.profile.role, 'student')

    def test_invalid_date_does_not_update_user(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse('accounts:profile'), {'first_name': 'New', 'date_of_birth': timezone.localdate() + timedelta(days=1)})
        self.assertContains(response, 'errorlist')
        self.user.refresh_from_db()
        self.assertEqual(self.user.first_name, '')

    def test_database_rejects_invalid_role(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            UserProfile.objects.filter(user=self.user).update(role='admin')

    def test_avatar_validation_and_reencoding(self):
        self.client.force_login(self.user)
        url = reverse('accounts:avatar_update')
        with TemporaryDirectory() as directory, override_settings(MEDIA_ROOT=directory):
            bad = SimpleUploadedFile('fake.jpg', b'not an image', content_type='image/jpeg')
            self.assertEqual(self.client.post(url, {'avatar': bad}).status_code, 400)
            stream = BytesIO()
            Image.new('RGB', (32, 32)).save(stream, 'PNG')
            good = SimpleUploadedFile('test.png', stream.getvalue(), content_type='image/png')
            self.assertRedirects(self.client.post(url, {'avatar': good}), reverse('accounts:profile'))
            self.user.profile.refresh_from_db()
            self.assertTrue(self.user.profile.avatar.name.endswith('.jpg'))
            with self.user.profile.avatar.open('rb') as file:
                self.assertEqual(Image.open(file).format, 'JPEG')

    def test_csrf_required_for_mutations(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.user)
        self.assertEqual(client.post(reverse('accounts:profile'), {'first_name': 'Changed'}).status_code, 403)
