from django.test import TestCase
from django.urls import reverse


class NavigationTests(TestCase):
    def test_main_pages(self):
        for name in ('core:home', 'accounts:login', 'accounts:register', 'courses:list'):
            with self.subTest(name=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)

    def test_old_bookmarks(self):
        for old, new in [('/main/', 'core:home'), ('/register/', 'accounts:register'), ('/main/courses/', 'courses:list'), ('/main/courses/demo/', 'courses:list')]:
            with self.subTest(old=old):
                self.assertRedirects(self.client.get(old), reverse(new))

    def test_old_demo_redirects(self):
        self.assertRedirects(self.client.get(reverse('learning:demo')), reverse('courses:list'))
