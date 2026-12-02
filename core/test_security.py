from django.contrib.auth import get_user_model
from django.test import TestCase, Client
from django.urls import reverse

from assessments.models import AssessmentAttempt
from courses.models import Course
from recommendations.models import SavedCourse


User = get_user_model()


class SecurityHardeningTests(TestCase):

    @classmethod
    def setUpTestData(cls):

        cls.student = User.objects.create_user(
            username="security_student",
            password="SecurityTest2026!",
        )

        cls.other_student = User.objects.create_user(
            username="security_other",
            password="SecurityTest2026!",
        )

        cls.admin = User.objects.create_user(
            username="security_admin",
            password="SecurityTest2026!",
            is_staff=True,
        )

        cls.attempt = AssessmentAttempt.objects.create(
            student=cls.other_student,
        )

    def setUp(self):

        self.client.force_login(self.student)

    def test_assessment_requires_login(self):

        self.client.logout()

        response = self.client.get(
            reverse("assessment_start")
        )

        self.assertEqual(response.status_code, 302)

        self.assertIn(
            "/accounts/login/",
            response.url,
        )

    def test_other_students_assessment_is_hidden(self):

        response = self.client.get(
            reverse(
                "assessment_take",
                args=[self.attempt.id],
            )
        )

        self.assertEqual(response.status_code, 404)

    def test_other_students_assessment_cannot_be_updated(self):

        response = self.client.post(
            reverse(
                "assessment_take",
                args=[self.attempt.id],
            ),
            {"action": "save"},
        )

        self.assertEqual(response.status_code, 404)

        self.assertEqual(
            self.attempt.answers.count(),
            0,
        )

    def test_other_students_assessment_cannot_be_deleted(self):

        response = self.client.post(
            reverse(
                "assessment_delete",
                args=[self.attempt.id],
            )
        )

        self.assertEqual(response.status_code, 404)

        self.assertTrue(
            AssessmentAttempt.objects.filter(
                pk=self.attempt.pk
            ).exists()
        )

    def test_other_students_results_are_hidden(self):

        self.attempt.is_completed = True
        self.attempt.save()

        response = self.client.get(
            reverse(
                "assessment_results",
                args=[self.attempt.id],
            )
        )

        self.assertEqual(response.status_code, 404)

    def test_student_cannot_access_admin_dashboard(self):

        response = self.client.get(
            reverse("admin_dashboard")
        )

        self.assertEqual(response.status_code, 403)

    def test_admin_cannot_access_student_assessment(self):

        self.client.force_login(self.admin)

        response = self.client.get(
            reverse("assessment_start")
        )

        self.assertEqual(response.status_code, 403)

    def test_assessment_post_requires_csrf_token(self):

        client = Client(enforce_csrf_checks=True)

        client.force_login(self.student)

        response = client.post(
            reverse("assessment_start")
        )

        self.assertEqual(response.status_code, 403)

        self.assertFalse(
            AssessmentAttempt.objects.filter(
                student=self.student
            ).exists()
        )

    def test_delete_post_requires_csrf_token(self):

        attempt = AssessmentAttempt.objects.create(
            student=self.student,
        )

        client = Client(enforce_csrf_checks=True)

        client.force_login(self.student)

        response = client.post(
            reverse(
                "assessment_delete",
                args=[attempt.id],
            )
        )

        self.assertEqual(response.status_code, 403)

        self.assertTrue(
            AssessmentAttempt.objects.filter(
                pk=attempt.pk
            ).exists()
        )

    def test_delete_get_does_not_delete_record(self):

        attempt = AssessmentAttempt.objects.create(
            student=self.student,
        )

        response = self.client.get(
            reverse(
                "assessment_delete",
                args=[attempt.id],
            )
        )

        self.assertEqual(response.status_code, 200)

        self.assertTrue(
            AssessmentAttempt.objects.filter(
                pk=attempt.pk
            ).exists()
        )

    def test_logout_get_is_rejected(self):

        response = self.client.get(
            reverse("logout")
        )

        self.assertEqual(response.status_code, 405)

        self.assertIn(
            "_auth_user_id",
            self.client.session,
        )

    def test_saved_courses_rejects_post(self):

        response = self.client.post(
            reverse("saved_courses")
        )

        self.assertEqual(response.status_code, 405)

    def test_save_course_rejects_get(self):

        response = self.client.get(
            reverse("save_course", args=[999999])
        )

        self.assertEqual(response.status_code, 405)

    def test_remove_course_rejects_get(self):

        response = self.client.get(
            reverse(
                "remove_saved_course",
                args=[999999],
            )
        )

        self.assertEqual(response.status_code, 405)

    def test_logout_requires_csrf_token(self):

        client = Client(enforce_csrf_checks=True)

        client.force_login(self.student)

        response = client.post(
            reverse("logout")
        )

        self.assertEqual(response.status_code, 403)

        self.assertIn(
            "_auth_user_id",
            client.session,
        )

    def test_invalid_assessment_id_returns_404(self):

        response = self.client.get(
            reverse(
                "assessment_take",
                args=[999999],
            )
        )

        self.assertEqual(response.status_code, 404)