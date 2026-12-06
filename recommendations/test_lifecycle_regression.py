from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from assessments.models import AssessmentQuestion, QuestionOption, OptionCourseScore, AssessmentAttempt
from assessments.configuration import get_assessment_signature
from courses.models import Course


class RecommendationLifecycleRegressionTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="regressionstudent")
        self.client.force_login(self.user)
        self.question = AssessmentQuestion.objects.create(question_text="Choose", category="Interest")
        self.option = QuestionOption.objects.create(question=self.question, option_text="First")
        QuestionOption.objects.create(question=self.question, option_text="Second")
        self.courses = []
        for i in range(4):
            course = Course.objects.create(name=f"Course {i}", abbreviation=f"C{i}")
            self.courses.append(course)
            OptionCourseScore.objects.create(option=self.option, course=course, score=10-i)

    def deactivate(self, course):
        course.is_active = False
        course.save(update_fields=["is_active"])

    def start(self):
        return AssessmentAttempt.objects.create(student=self.user, configuration_signature=get_assessment_signature())

    def submit(self, attempt):
        return self.client.post(reverse("assessment_take", args=[attempt.pk]), {f"question_{self.question.pk}": self.option.pk, "action": "submit"})

    def test_inactive_highest_score_excluded(self):
        self.deactivate(self.courses[0])
        attempt = self.start()
        self.assertRedirects(self.submit(attempt), reverse("assessment_results", args=[attempt.pk]))
        self.assertEqual(list(attempt.recommendations.order_by("rank").values_list("course_id", flat=True)), [c.pk for c in self.courses[1:]])

    def test_insufficient_eligible_courses_rolls_back(self):
        for course in self.courses[:2]:
            self.deactivate(course)
        attempt = self.start()
        response = self.submit(attempt)
        self.assertEqual(response.status_code, 200)
        self.assertIn("Insufficient scoring rules", str(response.context["form"].non_field_errors()))
        attempt.refresh_from_db()
        self.assertFalse(attempt.is_completed)
        self.assertIsNone(attempt.completed_at)
        self.assertFalse(attempt.answers.exists())
        self.assertFalse(attempt.recommendations.exists())

    def test_deactivation_blocks_signed_draft(self):
        attempt = self.start()
        self.deactivate(self.courses[0])
        self.assertRedirects(self.submit(attempt), reverse("assessment_history"))
        attempt.refresh_from_db()
        self.assertFalse(attempt.is_completed)
        self.assertFalse(attempt.answers.exists())
        self.assertFalse(attempt.recommendations.exists())

    def test_historical_results_preserved(self):
        attempt = self.start()
        self.assertEqual(self.submit(attempt).status_code, 302)
        before = list(attempt.recommendations.order_by("rank").values_list("course_id", "score", "rank"))
        self.assertEqual(len(before), 3)
        self.deactivate(self.courses[0])
        response = self.client.get(reverse("assessment_results", args=[attempt.pk]))
        self.assertContains(response, self.courses[0].name)
        self.assertEqual(list(attempt.recommendations.order_by("rank").values_list("course_id", "score", "rank")), before)
