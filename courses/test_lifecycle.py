from django.contrib.auth import get_user_model
from django.db.models.deletion import ProtectedError
from django.test import TestCase
from django.urls import reverse
from assessments.models import AssessmentAttempt, AssessmentQuestion, QuestionOption, OptionCourseScore
from assessments.configuration import get_assessment_signature
from recommendations.models import SavedCourse, Recommendation
from courses.models import Course

class CourseLifecycleTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="lifecycle", password="test-password")
        self.client.force_login(self.user)
        self.course = Course.objects.create(name="Lifecycle course", abbreviation="LC", is_active=False)

    def test_catalog_excludes_inactive(self):
        self.assertNotContains(self.client.get(reverse("course_list")), self.course.name)

    def test_guide_excludes_inactive(self):
        self.assertNotContains(self.client.get(reverse("study_guide_list")), self.course.name)

    def test_detail_remains_available(self):
        self.assertContains(self.client.get(reverse("course_detail", args=[self.course.pk])), "Inactive course")

    def test_inactive_cannot_be_saved(self):
        self.client.post(reverse("save_course", args=[self.course.pk]))
        self.assertFalse(SavedCourse.objects.filter(course=self.course).exists())

    def test_saved_history_protected_and_removable(self):
        SavedCourse.objects.create(student=self.user, course=self.course)
        with self.assertRaises(ProtectedError):
            self.course.delete()
        self.assertContains(self.client.get(reverse("saved_courses")), self.course.name)
        self.client.post(reverse("remove_saved_course", args=[self.course.pk]))
        self.assertFalse(SavedCourse.objects.filter(course=self.course).exists())

    def test_recommendation_protects_course(self):
        attempt = AssessmentAttempt.objects.create(student=self.user)
        Recommendation.objects.create(attempt=attempt, course=self.course, rank=1)
        with self.assertRaises(ProtectedError):
            self.course.delete()

    def test_reactivation_changes_signature(self):
        question = AssessmentQuestion.objects.create(question_text="Question", category="Interest")
        option = QuestionOption.objects.create(question=question, option_text="Option")
        OptionCourseScore.objects.create(option=option, course=self.course, score=1)
        before = get_assessment_signature()
        self.course.is_active = True
        self.course.save(update_fields=["is_active"])
        self.assertNotEqual(before, get_assessment_signature())
        self.assertContains(self.client.get(reverse("course_list")), self.course.name)
