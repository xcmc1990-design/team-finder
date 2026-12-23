import shutil
import tempfile

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse

from apps.projects.models import FavoriteProject, Project

User = get_user_model()
MEDIA_ROOT = tempfile.mkdtemp()


@override_settings(MEDIA_ROOT=MEDIA_ROOT)
class UserTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(MEDIA_ROOT, ignore_errors=True)

    def setUp(self):
        self.user = User.objects.create_user(
            'anna@example.com', 'Анна', 'Иванова', '+79990000001', 'pass-12345')
        self.other = User.objects.create_user(
            'oleg@example.com', 'Олег', 'Петров', '+79990000002', 'pass-12345')

    def registration_data(self, **changes):
        return {'email': 'new@example.com', 'name': 'Нина', 'surname': 'Орлова',
                'phone': '89990000003', 'password': 'Strong-pass-77', **changes}

    def test_registration_logs_in_and_normalizes_phone(self):
        response = self.client.post(
            reverse('users:register'), self.registration_data())
        self.assertRedirects(response, reverse('projects:project_list'))
        user = User.objects.get(email='new@example.com')
        self.assertEqual(user.phone, '+79990000003')
        self.assertTrue(user.avatar)
        self.assertEqual(int(self.client.session['_auth_user_id']), user.id)

    def test_registration_rejects_used_phone(self):
        response = self.client.post(
            reverse('users:register'), self.registration_data(phone='89990000001'))
        self.assertEqual(response.status_code, 200)
        self.assertIn('phone', response.context['form'].errors)

    def test_registration_rejects_weak_password(self):
        response = self.client.post(
            reverse('users:register'), self.registration_data(password='12345'))
        self.assertIn('password', response.context['form'].errors)

    def test_login_redirects_to_next_page(self):
        target = reverse('projects:create_project')
        response = self.client.post(
            f"{reverse('users:login')}?next={target}",
            {'email': 'anna@example.com', 'password': 'pass-12345'})
        self.assertRedirects(response, target)

    def test_login_ignores_external_next_url(self):
        response = self.client.post(
            f"{reverse('users:login')}?next=https://example.org/",
            {'email': 'anna@example.com', 'password': 'pass-12345'})
        self.assertRedirects(response, reverse('projects:project_list'))

    def test_logout_requires_post(self):
        self.client.force_login(self.user)
        self.assertEqual(
            self.client.get(reverse('users:logout')).status_code, 405)
        self.client.post(reverse('users:logout'))
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_contacts_are_hidden_from_guests(self):
        url = reverse('users:user_detail', args=[self.user.id])
        self.assertNotContains(self.client.get(url), self.user.phone)
        self.client.force_login(self.other)
        self.assertContains(self.client.get(url), self.user.phone)

    def test_profile_rejects_non_github_url(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse('users:edit_profile'), {
            'name': 'Анна', 'surname': 'Иванова', 'phone': '+79990000001',
            'about': '', 'github_url': 'https://example.com/anna'})
        self.assertIn('github_url', response.context['form'].errors)

    def test_participant_filters(self):
        project = Project.objects.create(name='API', owner=self.other)
        project.participants.add(self.other, self.user)
        FavoriteProject.objects.create(user=self.user, project=project)
        cases = [
            (self.user, 'favorite_authors', self.other),
            (self.user, 'participated_authors', self.other),
            (self.other, 'liked_my_projects', self.user),
            (self.other, 'my_project_participants', self.user),
        ]
        for viewer, name, expected in cases:
            with self.subTest(filter=name):
                self.client.force_login(viewer)
                response = self.client.get(
                    reverse('users:participants_list'), {'filter': name})
                self.assertEqual(list(response.context['participants']), [expected])
