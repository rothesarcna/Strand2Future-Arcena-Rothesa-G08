from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import StudentProfile
from assessments.models import (
    AssessmentQuestion,
    QuestionOption,
    OptionCourseScore,
    AssessmentAttempt,
    AttemptAnswer,
)
from courses.models import Course
from recommendations.models import Recommendation, SavedCourse
from recommendations.services import generate_recommendations


User = get_user_model()


class DashboardTests(TestCase):

    @classmethod
    def setUpTestData(cls):

        # ==========================================
        # TEST USERS
        # ==========================================

        cls.student = User.objects.create_user(
            username="dashboardstudent",
            email="student@example.com",
            password="StudentPass123!",
            first_name="Test",
            last_name="Student",
        )

        cls.other_student = User.objects.create_user(
            username="otherstudent",
            email="other@example.com",
            password="StudentPass123!",
        )

        cls.admin = User.objects.create_superuser(
            username="dashboardadmin",
            email="admin@example.com",
            password="AdminPass123!",
        )

        StudentProfile.objects.get_or_create(
            user=cls.student
        )

        StudentProfile.objects.get_or_create(
            user=cls.other_student
        )

        # ==========================================
        # TEST COURSES
        # ==========================================

        cls.course1 = Course.objects.create(
            name="Information Technology",
            abbreviation="BSIT",
            description="Software development and technology.",
            duration_years=4,
        )

        cls.course2 = Course.objects.create(
            name="Computer Science",
            abbreviation="BSCS",
            description="Computing and algorithms.",
            duration_years=4,
        )

        cls.course3 = Course.objects.create(
            name="Information Systems",
            abbreviation="BSIS",
            description="Business and technology.",
            duration_years=4,
        )

        # ==========================================
        # TEST QUESTIONS AND SCORING RULES
        # ==========================================

        cls.question = AssessmentQuestion.objects.create(
            question_text="Which activity interests you most?",
            category="Interest",
            order=1,
            is_active=True,
        )

        cls.option1 = QuestionOption.objects.create(
            question=cls.question,
            option_text="Programming",
        )

        cls.option2 = QuestionOption.objects.create(
            question=cls.question,
            option_text="Business Management",
        )

        for option in [cls.option1, cls.option2]:

            OptionCourseScore.objects.create(
                option=option,
                course=cls.course1,
                score=5,
            )

            OptionCourseScore.objects.create(
                option=option,
                course=cls.course2,
                score=3,
            )

            OptionCourseScore.objects.create(
                option=option,
                course=cls.course3,
                score=1,
            )

    # ==========================================
    # HELPER METHODS
    # ==========================================

    def create_completed_attempt(self, student=None):

        if student is None:
            student = self.student

        attempt = AssessmentAttempt.objects.create(
            student=student
        )

        AttemptAnswer.objects.create(
            attempt=attempt,
            question=self.question,
            selected_option=self.option1,
        )

        generate_recommendations(attempt)

        attempt.refresh_from_db()

        return attempt

    # ==========================================
    # PUBLIC AND AUTHENTICATION TESTS
    # ==========================================

    # TEST 1: Public homepage

    def test_public_homepage(self):

        response = self.client.get(
            reverse("home")
        )

        self.assertEqual(response.status_code, 200)

    # TEST 2: Guest dashboard restriction

    def test_guest_cannot_access_dashboard(self):

        response = self.client.get(
            reverse("dashboard")
        )

        self.assertEqual(response.status_code, 302)

    # TEST 3: Authenticated student homepage redirect

    def test_student_home_redirect(self):

        self.client.force_login(self.student)

        response = self.client.get(
            reverse("home")
        )

        self.assertRedirects(
            response,
            reverse("dashboard"),
        )

    # ==========================================
    # STUDENT DASHBOARD TESTS
    # ==========================================

    # TEST 4: Student dashboard access

    def test_student_dashboard_access(self):

        self.client.force_login(self.student)

        response = self.client.get(
            reverse("dashboard")
        )

        self.assertEqual(response.status_code, 200)

        self.assertTemplateUsed(
            response,
            "core/dashboard.html",
        )

    # TEST 5: Available course count

    def test_dashboard_course_count(self):

        self.client.force_login(self.student)

        response = self.client.get(
            reverse("dashboard")
        )

        self.assertEqual(
            response.context["total_courses"],
            3,
        )

    # TEST 6: Saved course count

    def test_dashboard_saved_course_count(self):

        SavedCourse.objects.create(
            student=self.student,
            course=self.course1,
        )

        SavedCourse.objects.create(
            student=self.student,
            course=self.course2,
        )

        self.client.force_login(self.student)

        response = self.client.get(
            reverse("dashboard")
        )

        self.assertEqual(
            response.context["saved_courses_count"],
            2,
        )

    # TEST 7: Completed assessment count

    def test_dashboard_completed_assessment_count(self):

        self.create_completed_attempt()

        self.create_completed_attempt()

        AssessmentAttempt.objects.create(
            student=self.student
        )

        self.client.force_login(self.student)

        response = self.client.get(
            reverse("dashboard")
        )

        self.assertEqual(
            response.context["completed_assessments"],
            2,
        )

    # TEST 8: Display unfinished assessment

    def test_dashboard_draft_assessment(self):

        draft = AssessmentAttempt.objects.create(
            student=self.student
        )

        self.client.force_login(self.student)

        response = self.client.get(
            reverse("dashboard")
        )

        self.assertEqual(
            response.context["draft_attempt"].id,
            draft.id,
        )

    # TEST 9: Display latest completed assessment

    def test_dashboard_latest_assessment(self):

        self.create_completed_attempt()

        latest_attempt = self.create_completed_attempt()

        self.client.force_login(self.student)

        response = self.client.get(
            reverse("dashboard")
        )

        self.assertEqual(
            response.context["latest_attempt"].id,
            latest_attempt.id,
        )

    # TEST 10: Display latest recommendations

    def test_dashboard_latest_recommendations(self):

        attempt = self.create_completed_attempt()

        self.client.force_login(self.student)

        response = self.client.get(
            reverse("dashboard")
        )

        recommendations = list(
            response.context["latest_recommendations"]
        )

        self.assertEqual(len(recommendations), 3)

        self.assertEqual(
            recommendations[0].course_id,
            self.course1.id,
        )

        self.assertTrue(
            all(
                item.attempt_id == attempt.id
                for item in recommendations
            )
        )

    # TEST 11: Display recently saved courses

    def test_dashboard_recent_saved_courses(self):

        SavedCourse.objects.create(
            student=self.student,
            course=self.course1,
        )

        SavedCourse.objects.create(
            student=self.student,
            course=self.course2,
        )

        self.client.force_login(self.student)

        response = self.client.get(
            reverse("dashboard")
        )

        saved_courses = list(
            response.context["recent_saved_courses"]
        )

        self.assertEqual(len(saved_courses), 2)

        self.assertEqual(
            {item.course_id for item in saved_courses},
            {self.course1.id, self.course2.id},
        )

    # TEST 12: Student dashboard data isolation

    def test_dashboard_data_isolation(self):

        self.create_completed_attempt(
            self.other_student
        )

        AssessmentAttempt.objects.create(
            student=self.other_student
        )

        SavedCourse.objects.create(
            student=self.other_student,
            course=self.course1,
        )

        self.client.force_login(self.student)

        response = self.client.get(
            reverse("dashboard")
        )

        self.assertEqual(
            response.context["saved_courses_count"],
            0,
        )

        self.assertEqual(
            response.context["completed_assessments"],
            0,
        )

        self.assertIsNone(
            response.context["draft_attempt"]
        )

        self.assertIsNone(
            response.context["latest_attempt"]
        )

    # TEST 13: New student empty dashboard

    def test_dashboard_empty_state(self):

        self.client.force_login(self.student)

        response = self.client.get(
            reverse("dashboard")
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.context["saved_courses_count"],
            0,
        )

        self.assertEqual(
            response.context["completed_assessments"],
            0,
        )

        self.assertEqual(
            len(response.context["latest_recommendations"]),
            0,
        )

        self.assertIsNone(
            response.context["draft_attempt"]
        )

    # ==========================================
    # ADMINISTRATOR DASHBOARD TESTS
    # ==========================================

    # TEST 14: Administrator dashboard access

    def test_admin_dashboard_access(self):

        self.client.force_login(self.admin)

        response = self.client.get(
            reverse("admin_dashboard")
        )

        self.assertEqual(response.status_code, 200)

        self.assertTemplateUsed(
            response,
            "core/admin_dashboard.html",
        )

    # TEST 15: Student cannot access admin dashboard

    def test_student_cannot_access_admin_dashboard(self):

        self.client.force_login(self.student)

        response = self.client.get(
            reverse("admin_dashboard")
        )

        self.assertEqual(response.status_code, 403)

    # TEST 16: Guest cannot access admin dashboard

    def test_guest_cannot_access_admin_dashboard(self):

        response = self.client.get(
            reverse("admin_dashboard")
        )

        self.assertEqual(response.status_code, 302)

    # TEST 17: Administrator role-based redirection

    def test_admin_redirect_from_student_dashboard(self):

        self.client.force_login(self.admin)

        response = self.client.get(
            reverse("dashboard")
        )

        self.assertRedirects(
            response,
            reverse("admin_dashboard"),
        )

    # TEST 18: Administrator database statistics

    def test_admin_dashboard_statistics(self):

        self.create_completed_attempt()

        AssessmentAttempt.objects.create(
            student=self.other_student
        )

        SavedCourse.objects.create(
            student=self.student,
            course=self.course1,
        )

        self.client.force_login(self.admin)

        response = self.client.get(
            reverse("admin_dashboard")
        )

        context = response.context

        self.assertEqual(context["total_students"], 2)

        self.assertEqual(context["total_courses"], 3)

        self.assertEqual(context["total_questions"], 1)

        self.assertEqual(context["active_questions"], 1)

        self.assertEqual(context["total_options"], 2)

        self.assertEqual(context["total_scoring_rules"], 6)

        self.assertEqual(context["total_assessments"], 2)

        self.assertEqual(context["completed_assessments"], 1)

        self.assertEqual(context["draft_assessments"], 1)

        self.assertEqual(context["total_recommendations"], 3)

        self.assertEqual(context["total_saved_courses"], 1)

    # ==========================================
    # SYSTEM INTEGRATION TESTS
    # ==========================================

    # TEST 19: Bookmark updates dashboard statistics

    def test_bookmark_updates_dashboard(self):

        self.client.force_login(self.student)

        self.client.post(
            reverse(
                "save_course",
                args=[self.course1.id],
            )
        )

        response = self.client.get(
            reverse("dashboard")
        )

        self.assertEqual(
            response.context["saved_courses_count"],
            1,
        )

        self.client.post(
            reverse(
                "remove_saved_course",
                args=[self.course1.id],
            )
        )

        response = self.client.get(
            reverse("dashboard")
        )

        self.assertEqual(
            response.context["saved_courses_count"],
            0,
        )

    # TEST 20: Complete assessment workflow integration

    def test_complete_assessment_workflow(self):

        self.client.force_login(self.student)

        # Start assessment

        response = self.client.post(
            reverse("assessment_start")
        )

        attempt = AssessmentAttempt.objects.get(
            student=self.student
        )

        self.assertRedirects(
            response,
            reverse(
                "assessment_take",
                args=[attempt.id],
            ),
        )

        # Submit assessment

        response = self.client.post(
            reverse(
                "assessment_take",
                args=[attempt.id],
            ),
            {
                f"question_{self.question.id}": self.option1.id,
                "action": "submit",
            },
        )

        self.assertRedirects(
            response,
            reverse(
                "assessment_results",
                args=[attempt.id],
            ),
        )

        # Verify assessment completion

        attempt.refresh_from_db()

        self.assertTrue(attempt.is_completed)

        self.assertEqual(
            Recommendation.objects.filter(
                attempt=attempt
            ).count(),
            3,
        )

        # Verify dashboard updates

        response = self.client.get(
            reverse("dashboard")
        )

        self.assertEqual(
            response.context["completed_assessments"],
            1,
        )

        self.assertEqual(
            len(response.context["latest_recommendations"]),
            3,
        )

        # Verify assessment history

        response = self.client.get(
            reverse("assessment_history")
        )

        self.assertIn(
            attempt.id,
            [
                item.id
                for item in response.context["attempts"]
            ],
        )

        # Delete assessment

        response = self.client.post(
            reverse(
                "assessment_delete",
                args=[attempt.id],
            )
        )

        self.assertRedirects(
            response,
            reverse("assessment_history"),
        )

        # Verify associated recommendations are deleted

        self.assertFalse(
            Recommendation.objects.filter(
                attempt_id=attempt.id
            ).exists()
        )

        # Verify dashboard statistics update

        response = self.client.get(
            reverse("dashboard")
        )

        self.assertEqual(
            response.context["completed_assessments"],
            0,
        )

        self.assertEqual(
            len(response.context["latest_recommendations"]),
            0,
        )