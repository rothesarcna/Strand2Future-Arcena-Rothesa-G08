from unittest.mock import patch
from django.contrib.auth.models import User
from django.db import IntegrityError
from django.test import TestCase
from django.urls import reverse
from accounts.models import StudentProfile


class AccountWorkflowRegressionTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="existing", email="existing@example.com", password="ExamplePass123!")
        self.profile, _ = StudentProfile.objects.get_or_create(user=self.user)
        self.data = dict(username="newstudent", first_name="New", last_name="Student", email="new@example.com", school_name="Test School", grade_level=StudentProfile.GRADE_CHOICES[0][0], strand="STEM", password1="UniquePass987!", password2="UniquePass987!")

    def test_registration_success(self):
        self.assertRedirects(self.client.post(reverse("register"), self.data), reverse("dashboard"))
        user = User.objects.get(username="newstudent")
        self.assertTrue(user.check_password(self.data["password1"]))
        self.assertTrue(StudentProfile.objects.filter(user=user, school_name="Test School").exists())

    def test_registration_duplicate_email(self):
        self.data["email"] = "EXISTING@example.com"
        self.assertContains(self.client.post(reverse("register"), self.data), "This email address is already registered.")
        self.assertFalse(User.objects.filter(username="newstudent").exists())

    def test_registration_integrity_error_visible(self):
        with patch("accounts.views.StudentRegistrationForm.save", side_effect=IntegrityError("simulated conflict")):
            response = self.client.post(reverse("register"), self.data)
        self.assertContains(response, "Account could not be saved.")
        self.assertFalse(User.objects.filter(username="newstudent").exists())

    def test_profile_success(self):
        self.client.force_login(self.user)
        self.assertRedirects(self.client.post(reverse("edit_profile"), self.data), reverse("profile"))
        self.user.refresh_from_db()
        self.profile.refresh_from_db()
        self.assertEqual(self.user.email, "new@example.com")
        self.assertEqual(self.profile.school_name, "Test School")

    def test_profile_duplicate_email(self):
        User.objects.create_user(username="other", email="new@example.com")
        self.client.force_login(self.user)
        self.assertContains(self.client.post(reverse("edit_profile"), self.data), "This email address is already in use.")
        self.user.refresh_from_db()
        self.assertEqual(self.user.email, "existing@example.com")

    def test_profile_integrity_error_rolls_back(self):
        self.client.force_login(self.user)
        with patch("accounts.views.StudentProfileForm.save", side_effect=IntegrityError("simulated conflict")):
            response = self.client.post(reverse("edit_profile"), self.data)
        self.assertContains(response, "Profile could not be saved.")
        self.user.refresh_from_db()
        self.assertEqual(self.user.email, "existing@example.com")
