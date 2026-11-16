from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class HomeViewTests(TestCase):
    def test_home_renders_for_authenticated_user(self):
        user = get_user_model().objects.create_user(username='admin', password='secret1234')

        self.client.force_login(user)
        response = self.client.get(reverse('dashboard'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'dashboard.html')

    def test_dashboard_is_public(self):
        response = self.client.get(reverse('dashboard'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'dashboard.html')

    def test_finder_is_public(self):
        response = self.client.get(reverse('finder'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'home.html')

    def test_dashboard_finds_it_room(self):
        user = get_user_model().objects.create_user(username='admin', password='secret1234')
        self.client.force_login(user)
        response = self.client.get(reverse('dashboard') + '?q=IT+2-101')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Information Technology Building')
        self.assertContains(response, '2nd Floor')
        self.assertContains(response, '101')

    def test_tracker_button_selects_unique_subject_from_search(self):
        response = self.client.get(reverse('dashboard'), {'q': 'LAB 4'})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['selected_subject'], 'IT304')
        self.assertContains(response, 'href="/ride/?subject=IT304" class="btn btn-primary mt-3"')

    def test_tracker_button_does_not_guess_between_subjects(self):
        response = self.client.get(reverse('dashboard'), {'q': 'LAB 6'})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['selected_subject'], '')

    def test_schedule_subjects_can_be_selected_or_tracked(self):
        response = self.client.get(reverse('dashboard'))

        self.assertEqual(response.status_code, 200)
        for code in ('IT302', 'IT304', 'IT303', 'ITE107', 'IT301', 'ITE106', 'Theology 5'):
            self.assertContains(response, f'name="tracker_subject" value="{code}"')
            encoded_code = code.replace(' ', '%20')
            self.assertContains(response, f'class="walk-link" href="/ride/?subject={encoded_code}"')
