from django.contrib.auth import get_user_model
from django.test import TestCase, Client
from django.urls import reverse
from courses.models import Course


class AdminCourseStatusTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.admin = User.objects.create_superuser(username="statusadmin", email="statusadmin@example.com", password="test-password")
        self.staff = User.objects.create_user(username="statusstaff", email="statusstaff@example.com", is_staff=True)
        self.student = User.objects.create_user(username="statusstudent", email="statusstudent@example.com")
        self.course = Course.objects.create(name="Test Course", abbreviation="TEST", description="Test", duration_years=4)
        self.url = reverse("set_course_status", args=[self.course.pk])

    def test_dashboard_controls(self):
        self.client.force_login(self.admin)
        self.assertContains(self.client.get(reverse("admin_dashboard")), "Course Availability")

    def test_toggle(self):
        self.client.force_login(self.admin)
        for action, expected in [("deactivate", False), ("activate", True)]:
            self.assertRedirects(self.client.post(self.url, {"action": action}), reverse("admin_dashboard"))
            self.course.refresh_from_db()
            self.assertEqual(self.course.is_active, expected)

    def test_permissions(self):
        self.assertEqual(self.client.post(self.url, {"action": "deactivate"}).status_code, 302)
        for user in (self.student, self.staff):
            self.client.force_login(user)
            self.assertEqual(self.client.post(self.url, {"action": "deactivate"}).status_code, 403)
        self.course.refresh_from_db()
        self.assertTrue(self.course.is_active)

    def test_get_and_invalid_action(self):
        self.client.force_login(self.admin)
        self.assertEqual(self.client.get(self.url).status_code, 405)
        self.assertEqual(self.client.post(self.url, {"action": "invalid"}).status_code, 400)
        self.course.refresh_from_db()
        self.assertTrue(self.course.is_active)

    def test_csrf_required(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.admin)
        self.assertEqual(client.post(self.url, {"action": "deactivate"}).status_code, 403)
