from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import StudentProfile

User = get_user_model()


class AccountTests(TestCase):

    @classmethod
    def setUpTestData(cls):

        cls.student = User.objects.create_user(
            username="teststudent",
            email="student@example.com",
            password="StudentPass123!",
            first_name="Test",
            last_name="Student",
        )

        StudentProfile.objects.get_or_create(
            user=cls.student
        )

        cls.admin = User.objects.create_superuser(
            username="testadmin",
            email="admin@example.com",
            password="AdminPass123!",
        )

    # TEST 1: Registration page
    def test_registration_page(self):

        response = self.client.get(
            reverse("register")
        )

        self.assertEqual(response.status_code, 200)

    # TEST 2: Login page
    def test_login_page(self):

        response = self.client.get(
            reverse("login")
        )

        self.assertEqual(response.status_code, 200)

    # TEST 3: Valid student login
    def test_valid_student_login(self):

        response = self.client.post(
            reverse("login"),
            {
                "username": "teststudent",
                "password": "StudentPass123!",
            }
        )

        self.assertRedirects(
            response,
            reverse("dashboard")
        )

        self.assertEqual(
            int(self.client.session["_auth_user_id"]),
            self.student.id
        )

    # TEST 4: Invalid login
    def test_invalid_login(self):

        response = self.client.post(
            reverse("login"),
            {
                "username": "teststudent",
                "password": "WrongPassword",
            }
        )

        self.assertEqual(response.status_code, 200)

        self.assertNotIn(
            "_auth_user_id",
            self.client.session
        )

    # TEST 5: Administrator login
    def test_admin_login_redirect(self):

        response = self.client.post(
            reverse("login"),
            {
                "username": "testadmin",
                "password": "AdminPass123!",
            }
        )

        self.assertRedirects(
            response,
            reverse("admin_dashboard")
        )

    # TEST 6: Password hashing
    def test_password_is_hashed(self):

        self.assertNotEqual(
            self.student.password,
            "StudentPass123!"
        )

        self.assertTrue(
            self.student.check_password(
                "StudentPass123!"
            )
        )

    # TEST 7: Student profile access
    def test_student_profile_access(self):

        self.client.force_login(self.student)

        response = self.client.get(
            reverse("profile")
        )

        self.assertEqual(response.status_code, 200)

    # TEST 8: Guest cannot access profile
    def test_guest_profile_restriction(self):

        response = self.client.get(
            reverse("profile")
        )

        self.assertEqual(response.status_code, 302)

    # TEST 9: Student cannot access admin dashboard
    def test_student_admin_restriction(self):

        self.client.force_login(self.student)

        response = self.client.get(
            reverse("admin_dashboard")
        )

        self.assertEqual(response.status_code, 403)

    # TEST 10: Administrator cannot access student profile
    def test_admin_student_profile_restriction(self):

        self.client.force_login(self.admin)

        response = self.client.get(
            reverse("profile")
        )

        self.assertEqual(response.status_code, 403)

    # TEST 11: Successful logout
    def test_logout(self):

        self.client.force_login(self.student)

        response = self.client.post(
            reverse("logout")
        )

        self.assertRedirects(
            response,
            reverse("home")
        )

        self.assertNotIn(
            "_auth_user_id",
            self.client.session
        )

    # TEST 12: Logout must use POST
    def test_logout_requires_post(self):

        self.client.force_login(self.student)

        response = self.client.get(
            reverse("logout")
        )

        self.assertEqual(response.status_code, 405)

        self.assertIn(
            "_auth_user_id",
            self.client.session
        )