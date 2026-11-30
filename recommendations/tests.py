from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from accounts.models import StudentProfile
from assessments.models import (
    AssessmentQuestion,
    QuestionOption,
    OptionCourseScore,
    AssessmentAttempt,
    AttemptAnswer,
)
from courses.models import Course

from .models import Recommendation, SavedCourse
from .services import generate_recommendations


User = get_user_model()


class RecommendationTests(TestCase):

    @classmethod
    def setUpTestData(cls):

        # ==========================================
        # TEST USERS
        # ==========================================

        cls.student = User.objects.create_user(
            username="recommendationstudent",
            password="StudentPass123!",
        )

        cls.other_student = User.objects.create_user(
            username="otherstudent",
            password="StudentPass123!",
        )

        cls.admin = User.objects.create_superuser(
            username="recommendationadmin",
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
            description="Business and information technology.",
            duration_years=4,
        )

        cls.course4 = Course.objects.create(
            name="Business Administration",
            abbreviation="BSBA",
            description="Business and management.",
            duration_years=4,
        )

        # ==========================================
        # TEST ASSESSMENT QUESTIONS
        # ==========================================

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

        # ==========================================
        # WEIGHTED SCORING RULES
        # ==========================================

        scoring_rules = [
            (cls.option1, cls.course1, 5),
            (cls.option1, cls.course2, 4),
            (cls.option1, cls.course3, 2),
            (cls.option1, cls.course4, 1),

            (cls.option3, cls.course1, 5),
            (cls.option3, cls.course2, 3),
            (cls.option3, cls.course3, 2),
            (cls.option3, cls.course4, 1),

            (cls.option2, cls.course4, 5),
            (cls.option2, cls.course3, 4),
            (cls.option2, cls.course1, 1),

            (cls.option4, cls.course4, 5),
            (cls.option4, cls.course3, 3),
            (cls.option4, cls.course1, 1),
        ]

        for option, course, score in scoring_rules:

            OptionCourseScore.objects.create(
                option=option,
                course=course,
                score=score,
            )

    def setUp(self):

        self.client.force_login(self.student)

    # ==========================================
    # HELPER METHODS
    # ==========================================

    def create_answered_attempt(self, student=None):

        if student is None:
            student = self.student

        attempt = AssessmentAttempt.objects.create(
            student=student
        )

        AttemptAnswer.objects.create(
            attempt=attempt,
            question=self.question1,
            selected_option=self.option1,
        )

        AttemptAnswer.objects.create(
            attempt=attempt,
            question=self.question2,
            selected_option=self.option3,
        )

        return attempt

    def create_completed_attempt(self, student=None):

        attempt = self.create_answered_attempt(student)

        generate_recommendations(attempt)

        attempt.refresh_from_db()

        return attempt

    # ==========================================
    # RECOMMENDATION ENGINE TESTS
    # ==========================================

    # TEST 1: Generate exactly three recommendations

    def test_generate_three_recommendations(self):

        attempt = self.create_answered_attempt()

        generate_recommendations(attempt)

        self.assertEqual(
            Recommendation.objects.filter(
                attempt=attempt
            ).count(),
            3,
        )

    # TEST 2: Verify weighted scoring accuracy

    def test_weighted_scoring_accuracy(self):

        attempt = self.create_completed_attempt()

        recommendations = list(
            Recommendation.objects.filter(
                attempt=attempt
            ).order_by("rank")
        )

        self.assertEqual(
            [item.score for item in recommendations],
            [10, 7, 4],
        )

    # TEST 3: Verify course ranking accuracy

    def test_course_ranking_accuracy(self):

        attempt = self.create_completed_attempt()

        recommendations = list(
            Recommendation.objects.filter(
                attempt=attempt
            ).order_by("rank")
        )

        self.assertEqual(
            [item.course_id for item in recommendations],
            [
                self.course1.id,
                self.course2.id,
                self.course3.id,
            ],
        )

        self.assertEqual(
            [item.rank for item in recommendations],
            [1, 2, 3],
        )

    # TEST 4: Exclude lower-ranked courses

    def test_exclude_lower_ranked_course(self):

        attempt = self.create_completed_attempt()

        self.assertFalse(
            Recommendation.objects.filter(
                attempt=attempt,
                course=self.course4,
            ).exists()
        )

    # TEST 5: Mark assessment as completed

    def test_assessment_completion_status(self):

        attempt = self.create_completed_attempt()

        self.assertTrue(attempt.is_completed)

        self.assertIsNotNone(attempt.completed_at)

    # TEST 6: Prevent duplicate recommendations

    def test_prevent_duplicate_recommendations(self):

        attempt = self.create_completed_attempt()

        generate_recommendations(attempt)

        self.assertEqual(
            Recommendation.objects.filter(
                attempt=attempt
            ).count(),
            3,
        )

    # TEST 7: Generate recommendation explanations

    def test_recommendation_explanations(self):

        attempt = self.create_completed_attempt()

        recommendations = Recommendation.objects.filter(
            attempt=attempt
        )

        for recommendation in recommendations:

            self.assertTrue(
                recommendation.explanation.strip()
            )

    # TEST 8: Reject incomplete assessments

    def test_reject_incomplete_assessment(self):

        attempt = AssessmentAttempt.objects.create(
            student=self.student
        )

        AttemptAnswer.objects.create(
            attempt=attempt,
            question=self.question1,
            selected_option=self.option1,
        )

        with self.assertRaises(ValidationError):

            generate_recommendations(attempt)

        attempt.refresh_from_db()

        self.assertFalse(attempt.is_completed)

        self.assertFalse(
            Recommendation.objects.filter(
                attempt=attempt
            ).exists()
        )

    # TEST 9: Different answers change recommendations

    def test_different_answers_change_rankings(self):

        attempt = AssessmentAttempt.objects.create(
            student=self.student
        )

        AttemptAnswer.objects.create(
            attempt=attempt,
            question=self.question1,
            selected_option=self.option2,
        )

        AttemptAnswer.objects.create(
            attempt=attempt,
            question=self.question2,
            selected_option=self.option4,
        )

        generate_recommendations(attempt)

        top_recommendation = Recommendation.objects.get(
            attempt=attempt,
            rank=1,
        )

        self.assertEqual(
            top_recommendation.course_id,
            self.course4.id,
        )

        self.assertEqual(
            top_recommendation.score,
            10,
        )

    # ==========================================
    # RECOMMENDATION RESULTS AND SECURITY
    # ==========================================

    # TEST 10: Display completed assessment results

    def test_display_assessment_results(self):

        attempt = self.create_completed_attempt()

        response = self.client.get(
            reverse(
                "assessment_results",
                args=[attempt.id],
            )
        )

        self.assertEqual(response.status_code, 200)

        self.assertContains(
            response,
            self.course1.name,
        )

    # TEST 11: Prevent access to another student's results

    def test_other_student_results_are_protected(self):

        attempt = self.create_completed_attempt(
            self.other_student
        )

        response = self.client.get(
            reverse(
                "assessment_results",
                args=[attempt.id],
            )
        )

        self.assertEqual(response.status_code, 404)

    # TEST 12: Prevent access to unfinished results

    def test_unfinished_results_are_unavailable(self):

        attempt = self.create_answered_attempt()

        response = self.client.get(
            reverse(
                "assessment_results",
                args=[attempt.id],
            )
        )

        self.assertEqual(response.status_code, 404)

    # TEST 13: Administrator cannot access student results

    def test_admin_cannot_access_results(self):

        attempt = self.create_completed_attempt()

        self.client.force_login(self.admin)

        response = self.client.get(
            reverse(
                "assessment_results",
                args=[attempt.id],
            )
        )

        self.assertEqual(response.status_code, 403)

    # TEST 14: Guest cannot access results

    def test_guest_cannot_access_results(self):

        attempt = self.create_completed_attempt()

        self.client.logout()

        response = self.client.get(
            reverse(
                "assessment_results",
                args=[attempt.id],
            )
        )

        self.assertEqual(response.status_code, 302)

    # ==========================================
    # SAVED COURSE TESTS
    # ==========================================

    # TEST 15: Save a course

    def test_save_course(self):

        response = self.client.post(
            reverse(
                "save_course",
                args=[self.course1.id],
            )
        )

        self.assertEqual(response.status_code, 302)

        self.assertTrue(
            SavedCourse.objects.filter(
                student=self.student,
                course=self.course1,
            ).exists()
        )

    # TEST 16: Prevent duplicate saved courses

    def test_prevent_duplicate_saved_courses(self):

        url = reverse(
            "save_course",
            args=[self.course1.id],
        )

        self.client.post(url)

        self.client.post(url)

        self.assertEqual(
            SavedCourse.objects.filter(
                student=self.student,
                course=self.course1,
            ).count(),
            1,
        )

    # TEST 17: Display saved courses

    def test_display_saved_courses(self):

        SavedCourse.objects.create(
            student=self.student,
            course=self.course1,
        )

        response = self.client.get(
            reverse("saved_courses")
        )

        self.assertEqual(response.status_code, 200)

        self.assertContains(
            response,
            self.course1.name,
        )

    # TEST 18: Remove saved course

    def test_remove_saved_course(self):

        SavedCourse.objects.create(
            student=self.student,
            course=self.course1,
        )

        response = self.client.post(
            reverse(
                "remove_saved_course",
                args=[self.course1.id],
            )
        )

        self.assertEqual(response.status_code, 302)

        self.assertFalse(
            SavedCourse.objects.filter(
                student=self.student,
                course=self.course1,
            ).exists()
        )

    # TEST 19: Saved courses are isolated by student

    def test_saved_courses_are_isolated(self):

        SavedCourse.objects.create(
            student=self.student,
            course=self.course1,
        )

        SavedCourse.objects.create(
            student=self.other_student,
            course=self.course2,
        )

        response = self.client.get(
            reverse("saved_courses")
        )

        saved_courses = response.context["saved_courses"]

        self.assertEqual(saved_courses.count(), 1)

        self.assertEqual(
            saved_courses.first().course_id,
            self.course1.id,
        )

    # TEST 20: Prevent removal of another student's bookmark

    def test_cannot_remove_other_students_bookmark(self):

        SavedCourse.objects.create(
            student=self.other_student,
            course=self.course1,
        )

        self.client.post(
            reverse(
                "remove_saved_course",
                args=[self.course1.id],
            )
        )

        self.assertTrue(
            SavedCourse.objects.filter(
                student=self.other_student,
                course=self.course1,
            ).exists()
        )

    # TEST 21: Saving requires POST

    def test_save_course_requires_post(self):

        response = self.client.get(
            reverse(
                "save_course",
                args=[self.course1.id],
            )
        )

        self.assertEqual(response.status_code, 405)

        self.assertFalse(
            SavedCourse.objects.filter(
                student=self.student,
                course=self.course1,
            ).exists()
        )

    # TEST 22: Removing requires POST

    def test_remove_course_requires_post(self):

        SavedCourse.objects.create(
            student=self.student,
            course=self.course1,
        )

        response = self.client.get(
            reverse(
                "remove_saved_course",
                args=[self.course1.id],
            )
        )

        self.assertEqual(response.status_code, 405)

        self.assertTrue(
            SavedCourse.objects.filter(
                student=self.student,
                course=self.course1,
            ).exists()
        )

    # TEST 23: Administrator cannot save courses

    def test_admin_cannot_save_courses(self):

        self.client.force_login(self.admin)

        response = self.client.post(
            reverse(
                "save_course",
                args=[self.course1.id],
            )
        )

        self.assertEqual(response.status_code, 403)

        self.assertFalse(
            SavedCourse.objects.filter(
                student=self.admin
            ).exists()
        )

    # TEST 24: Guest cannot save courses

    def test_guest_cannot_save_courses(self):

        self.client.logout()

        response = self.client.post(
            reverse(
                "save_course",
                args=[self.course1.id],
            )
        )

        self.assertEqual(response.status_code, 302)

        self.assertFalse(
            SavedCourse.objects.exists()
        )

    # TEST 25: Bookmark state in course details

    def test_course_detail_bookmark_state(self):

        SavedCourse.objects.create(
            student=self.student,
            course=self.course1,
        )

        response = self.client.get(
            reverse(
                "course_detail",
                args=[self.course1.id],
            )
        )

        self.assertEqual(response.status_code, 200)

        self.assertTrue(
            response.context["is_saved"]
        )

    # TEST 26: Bookmark state in assessment results

    def test_results_bookmark_state(self):

        attempt = self.create_completed_attempt()

        SavedCourse.objects.create(
            student=self.student,
            course=self.course1,
        )

        response = self.client.get(
            reverse(
                "assessment_results",
                args=[attempt.id],
            )
        )

        self.assertEqual(response.status_code, 200)

        self.assertIn(
            self.course1.id,
            response.context["saved_course_ids"],
        )

    # TEST 27: Prevent unsafe external redirects

    def test_prevent_external_redirect(self):

        response = self.client.post(
            reverse(
                "save_course",
                args=[self.course1.id],
            ),
            {
                "next": "https://example.com"
            },
        )

        self.assertRedirects(
            response,
            reverse("saved_courses"),
        )

    # TEST 28: Reject nonexistent course

    def test_save_nonexistent_course(self):

        response = self.client.post(
            reverse(
                "save_course",
                args=[999999],
            )
        )

        self.assertEqual(response.status_code, 404)