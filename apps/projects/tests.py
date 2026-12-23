import shutil
import tempfile

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import FavoriteProject, Project

User = get_user_model()
MEDIA_ROOT = tempfile.mkdtemp()


@override_settings(MEDIA_ROOT=MEDIA_ROOT)
class ProjectTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(MEDIA_ROOT, ignore_errors=True)

    def setUp(self):
        self.owner = User.objects.create_user(
            'owner@example.com', 'Анна', 'Иванова', '+79990000001', 'pass-12345')
        self.member = User.objects.create_user(
            'member@example.com', 'Олег', 'Петров', '+79990000002', 'pass-12345')
        self.project = Project.objects.create(name='API', owner=self.owner)

    def url(self, name):
        return reverse(f'projects:{name}', args=[self.project.id])

    def test_home_redirects_to_project_list(self):
        self.assertRedirects(
            self.client.get('/'), reverse('projects:project_list'))

    def test_guest_is_sent_to_login(self):
        url = reverse('projects:create_project')
        self.assertRedirects(
            self.client.get(url), f"{reverse('users:login')}?next={url}")

    def test_list_shows_only_open_projects(self):
        Project.objects.create(name='Archive', owner=self.owner, status='closed')
        response = self.client.get(reverse('projects:project_list'))
        self.assertEqual(list(response.context['projects']), [self.project])

    def test_author_becomes_participant(self):
        self.client.force_login(self.owner)
        self.client.post(reverse('projects:create_project'), {
            'name': 'Bot', 'description': '', 'github_url': '', 'status': 'open'})
        project = Project.objects.get(name='Bot')
        self.assertEqual(project.owner, self.owner)
        self.assertTrue(project.is_participant(self.owner))

    def test_only_owner_can_edit(self):
        self.client.force_login(self.member)
        self.client.post(self.url('edit_project'), {
            'name': 'Changed', 'status': 'open'})
        self.project.refresh_from_db()
        self.assertEqual(self.project.name, 'API')

    def test_edit_page_contains_current_values(self):
        self.client.force_login(self.owner)
        self.assertContains(
            self.client.get(self.url('edit_project')), 'value="API"')

    def test_toggle_favorite(self):
        self.client.force_login(self.member)
        self.assertTrue(
            self.client.post(self.url('toggle_favorite')).json()['favorited'])
        self.assertContains(
            self.client.get(reverse('projects:favorite_projects')), 'API')
        self.assertFalse(
            self.client.post(self.url('toggle_favorite')).json()['favorited'])
        self.assertFalse(FavoriteProject.objects.exists())

    def test_join_and_leave(self):
        self.client.force_login(self.member)
        self.client.post(self.url('toggle_participate'))
        self.assertTrue(self.project.is_participant(self.member))
        self.client.post(self.url('toggle_participate'))
        self.assertFalse(self.project.is_participant(self.member))

    def test_cannot_join_closed_project(self):
        self.project.status = 'closed'
        self.project.save()
        self.client.force_login(self.member)
        response = self.client.post(self.url('toggle_participate'))
        self.assertEqual(response.status_code, 400)
        self.assertFalse(self.project.is_participant(self.member))

    def test_only_owner_can_complete(self):
        self.client.force_login(self.member)
        self.assertEqual(
            self.client.post(self.url('complete_project')).status_code, 403)
        self.client.force_login(self.owner)
        self.assertEqual(
            self.client.post(self.url('complete_project')).status_code, 200)
        self.project.refresh_from_db()
        self.assertEqual(self.project.status, 'closed')
