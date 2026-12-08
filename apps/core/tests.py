from django.test import TestCase
from django.urls import reverse


class NavigationTests(TestCase):
    def test_main_pages(self):
        for name in ('core:home', 'accounts:login', 'accounts:register', 'courses:list', 'learning:demo'):
            with self.subTest(name=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)

    def test_old_bookmarks(self):
        for old, new in [('/main/', 'core:home'), ('/register/', 'accounts:register'), ('/main/courses/', 'courses:list'), ('/main/courses/demo/', 'learning:demo')]:
            with self.subTest(old=old):
                self.assertRedirects(self.client.get(old), reverse(new))

    def test_demo_assets(self):
        response = self.client.get(reverse('learning:demo'))
        self.assertContains(response, '/static/learning/demo.css')
        self.assertContains(response, '/static/learning/demo.js')
