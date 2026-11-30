from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from accounts.models import StudentProfile
from courses.models import Course
from recommendations.models import Recommendation

from .models import (
    AssessmentQuestion,
    QuestionOption,
    OptionCourseScore,
    AssessmentAttempt,
    AttemptAnswer,
)

User = get_user_model()


class AssessmentTests(TestCase):

    @classmethod
    def setUpTestData(cls):

        # Create student accounts
        cls.student = User.objects.create_user(
            username="assessmentstudent",
            password="StudentPass123!",
        )

        cls.other_student = User.objects.create_user(
            username="otherstudent",
            password="StudentPass123!",
        )

        StudentProfile.objects.get_or_create(
            user=cls.student
        )

        StudentProfile.objects.get_or_create(
            user=cls.other_student
        )

        # Create administrator
        cls.admin = User.objects.create_superuser(
            username="assessmentadmin",
            password="AdminPass123!",
        )

        # Create courses
        cls.course1 = Course.objects.create(
            name="Information Technology",
            abbreviation="BSIT",
            description="Technology and software development.",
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
            description="Business and information technology.",
            duration_years=4,
        )

        # Create assessment questions
        cls.question1 = AssessmentQuestion.objects.create(
            question_text="Which activity interests you most?",
            category="Interest",
            order=1,
            is_active=True,
        )

        cls.question2 = AssessmentQuestion.objects.create(
            question_text="Which skill would you like to develop?",
            category="Skills",
            order=2,
            is_active=True,
        )

        # Create answer options
        cls.option1 = QuestionOption.objects.create(
            question=cls.question1,
            option_text="Programming",
        )

        cls.option2 = QuestionOption.objects.create(
            question=cls.question1,
            option_text="Business Management",
        )

        cls.option3 = QuestionOption.objects.create(
            question=cls.question2,
            option_text="Problem Solving",
        )

        cls.option4 = QuestionOption.objects.create(
            question=cls.question2,
            option_text="Communication",
        )

        # Create weighted scoring rules
        for option in [
            cls.option1,
            cls.option2,
            cls.option3,
            cls.option4,
        ]:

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

    def setUp(self):

        self.client.force_login(self.student)

    def create_attempt(self):

        return AssessmentAttempt.objects.create(
            student=self.student
        )

    def complete_answers(self):

        return {
            f"question_{self.question1.id}": self.option1.id,
            f"question_{self.question2.id}": self.option3.id,
            "action": "submit",
        }

    # TEST 1: Assessment start page
    def test_assessment_start_page(self):

        response = self.client.get(
            reverse("assessment_start")
        )

        self.assertEqual(response.status_code, 200)

    # TEST 2: Guest restriction
    def test_guest_cannot_access_assessment(self):

        self.client.logout()

        response = self.client.get(
            reverse("assessment_start")
        )

        self.assertEqual(response.status_code, 302)

    # TEST 3: Administrator restriction
    def test_admin_cannot_access_assessment(self):

        self.client.force_login(self.admin)

        response = self.client.get(
            reverse("assessment_start")
        )

        self.assertEqual(response.status_code, 403)

    # TEST 4: Create assessment attempt
    def test_create_assessment_attempt(self):

        response = self.client.post(
            reverse("assessment_start")
        )

        self.assertEqual(
            AssessmentAttempt.objects.filter(
                student=self.student
            ).count(),
            1
        )

        attempt = AssessmentAttempt.objects.get(
            student=self.student
        )

        self.assertRedirects(
            response,
            reverse("assessment_take", args=[attempt.id])
        )

        self.assertFalse(attempt.is_completed)

    # TEST 5: Resume existing draft
    def test_resume_existing_draft(self):

        attempt = self.create_attempt()

        response = self.client.post(
            reverse("assessment_start")
        )

        self.assertRedirects(
            response,
            reverse("assessment_take", args=[attempt.id])
        )

        self.assertEqual(
            AssessmentAttempt.objects.filter(
                student=self.student
            ).count(),
            1
        )

    # TEST 6: Display assessment questions
    def test_display_assessment_questions(self):

        attempt = self.create_attempt()

        response = self.client.get(
            reverse("assessment_take", args=[attempt.id])
        )

        self.assertEqual(response.status_code, 200)

        self.assertContains(
            response,
            self.question1.question_text
        )

        self.assertContains(
            response,
            self.question2.question_text
        )

    # TEST 7: Save partial answers
    def test_save_partial_assessment(self):

        attempt = self.create_attempt()

        response = self.client.post(
            reverse("assessment_take", args=[attempt.id]),
            {
                f"question_{self.question1.id}": self.option1.id,
                "action": "save",
            }
        )

        self.assertEqual(response.status_code, 302)

        self.assertEqual(
            AttemptAnswer.objects.filter(
                attempt=attempt
            ).count(),
            1
        )

        attempt.refresh_from_db()

        self.assertFalse(attempt.is_completed)

    # TEST 8: Restore saved answers
    def test_restore_saved_answers(self):

        attempt = self.create_attempt()

        AttemptAnswer.objects.create(
            attempt=attempt,
            question=self.question1,
            selected_option=self.option1,
        )

        response = self.client.get(
            reverse("assessment_take", args=[attempt.id])
        )

        self.assertEqual(response.status_code, 200)

        form = response.context["form"]

        saved_value = form[
            f"question_{self.question1.id}"
        ].value()

        self.assertEqual(
            str(saved_value),
            str(self.option1.id)
        )

    # TEST 9: Reject incomplete submission
    def test_reject_incomplete_submission(self):

        attempt = self.create_attempt()

        response = self.client.post(
            reverse("assessment_take", args=[attempt.id]),
            {
                f"question_{self.question1.id}": self.option1.id,
                "action": "submit",
            }
        )

        self.assertEqual(response.status_code, 200)

        attempt.refresh_from_db()

        self.assertFalse(attempt.is_completed)

        self.assertEqual(
            Recommendation.objects.filter(
                attempt=attempt
            ).count(),
            0
        )

    # TEST 10: Reject invalid answer option
    def test_reject_invalid_answer_option(self):

        attempt = self.create_attempt()

        response = self.client.post(
            reverse("assessment_take", args=[attempt.id]),
            {
                # Option belongs to question 2, not question 1
                f"question_{self.question1.id}": self.option3.id,
                f"question_{self.question2.id}": self.option3.id,
                "action": "submit",
            }
        )

        self.assertEqual(response.status_code, 200)

        attempt.refresh_from_db()

        self.assertFalse(attempt.is_completed)

        self.assertEqual(
            Recommendation.objects.filter(
                attempt=attempt
            ).count(),
            0
        )

    # TEST 11: Complete assessment
    def test_complete_assessment(self):

        attempt = self.create_attempt()

        response = self.client.post(
            reverse("assessment_take", args=[attempt.id]),
            self.complete_answers()
        )

        attempt.refresh_from_db()

        self.assertTrue(attempt.is_completed)

        self.assertIsNotNone(attempt.completed_at)

        self.assertEqual(
            AttemptAnswer.objects.filter(
                attempt=attempt
            ).count(),
            2
        )

        self.assertEqual(
            Recommendation.objects.filter(
                attempt=attempt
            ).count(),
            3
        )

        self.assertRedirects(
            response,
            reverse("assessment_results", args=[attempt.id])
        )

    # TEST 12: Completed assessment cannot be edited
    def test_completed_assessment_redirects(self):

        attempt = self.create_attempt()

        self.client.post(
            reverse("assessment_take", args=[attempt.id]),
            self.complete_answers()
        )

        response = self.client.get(
            reverse("assessment_take", args=[attempt.id])
        )

        self.assertRedirects(
            response,
            reverse("assessment_results", args=[attempt.id])
        )

    # TEST 13: Assessment history
    def test_assessment_history(self):

        attempt = self.create_attempt()

        response = self.client.get(
            reverse("assessment_history")
        )

        self.assertEqual(response.status_code, 200)

        self.assertIn(
            attempt.id,
            [
                item.id
                for item in response.context["attempts"]
            ]
        )

    # TEST 14: Delete assessment
    def test_delete_assessment(self):

        attempt = self.create_attempt()

        AttemptAnswer.objects.create(
            attempt=attempt,
            question=self.question1,
            selected_option=self.option1,
        )

        response = self.client.post(
            reverse("assessment_delete", args=[attempt.id])
        )

        self.assertRedirects(
            response,
            reverse("assessment_history")
        )

        self.assertFalse(
            AssessmentAttempt.objects.filter(
                id=attempt.id
            ).exists()
        )

        self.assertFalse(
            AttemptAnswer.objects.filter(
                attempt_id=attempt.id
            ).exists()
        )

    # TEST 15: Assessment ownership protection
    def test_other_student_assessment_is_protected(self):

        attempt = AssessmentAttempt.objects.create(
            student=self.other_student
        )

        take_response = self.client.get(
            reverse("assessment_take", args=[attempt.id])
        )

        delete_response = self.client.post(
            reverse("assessment_delete", args=[attempt.id])
        )

        self.assertEqual(take_response.status_code, 404)

        self.assertEqual(delete_response.status_code, 404)

        self.assertTrue(
            AssessmentAttempt.objects.filter(
                id=attempt.id
            ).exists()
        )

    # TEST 16: Administrator cannot start an assessment
    def test_admin_cannot_create_assessment(self):

        self.client.force_login(self.admin)

        response = self.client.post(
            reverse("assessment_start")
        )

        self.assertEqual(response.status_code, 403)

        self.assertFalse(
            AssessmentAttempt.objects.filter(
                student=self.admin
            ).exists()
        )

    # TEST 17: Administrator cannot access assessment history
    def test_admin_cannot_access_assessment_history(self):

        self.client.force_login(self.admin)

        response = self.client.get(
            reverse("assessment_history")
        )

        self.assertEqual(response.status_code, 403)

    # TEST 18: Administrator cannot delete assessments
    def test_admin_cannot_delete_assessment(self):

        attempt = self.create_attempt()

        self.client.force_login(self.admin)

        response = self.client.post(
            reverse("assessment_delete", args=[attempt.id])
        )

        self.assertEqual(response.status_code, 403)

        self.assertTrue(
            AssessmentAttempt.objects.filter(
                id=attempt.id
            ).exists()
        )

    # TEST 19: Administrator cannot take assessments
    def test_admin_cannot_take_assessment(self):

        attempt = self.create_attempt()

        self.client.force_login(self.admin)

        response = self.client.get(
            reverse("assessment_take", args=[attempt.id])
        )

        self.assertEqual(response.status_code, 403)        