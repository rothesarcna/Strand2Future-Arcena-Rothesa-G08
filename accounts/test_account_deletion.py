from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse
from accounts.models import StudentProfile
from assessments.models import AssessmentAttempt, AssessmentQuestion, QuestionOption, AttemptAnswer
from courses.models import Course
from recommendations.models import Recommendation, SavedCourse


class AccountDeletionTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        User = get_user_model()
        cls.student = User.objects.create_user(username='delete_student', password='TestPass123!')
        cls.other = User.objects.create_user(username='other_student', password='TestPass123!')
        cls.admin = User.objects.create_user(username='delete_admin', password='TestPass123!', is_staff=True)
        StudentProfile.objects.get_or_create(user=cls.student)
        cls.course = Course.objects.create(name='Test Course', abbreviation='TEST', duration_years=4)
        cls.attempt = AssessmentAttempt.objects.create(student=cls.student)
        cls.question = AssessmentQuestion.objects.create(question_text='Test question', category='Interest', order=1)
        cls.option = QuestionOption.objects.create(question=cls.question, option_text='Test answer')
        AttemptAnswer.objects.create(attempt=cls.attempt, question=cls.question, selected_option=cls.option)
        Recommendation.objects.create(attempt=cls.attempt, course=cls.course, rank=1, score=5)
        SavedCourse.objects.create(student=cls.student, course=cls.course)
        SavedCourse.objects.create(student=cls.other, course=cls.course)

    def setUp(self):
        self.url = reverse('delete_account')
        self.client.force_login(self.student)

    def test_get_does_not_delete(self):
        self.assertEqual(self.client.get(self.url).status_code, 200)
        self.assertTrue(get_user_model().objects.filter(pk=self.student.pk).exists())

    def test_wrong_password(self):
        self.assertEqual(self.client.post(self.url, {'password': 'wrong'}).status_code, 400)
        self.assertTrue(get_user_model().objects.filter(pk=self.student.pk).exists())

    def test_missing_password(self):
        self.assertEqual(self.client.post(self.url, {}).status_code, 400)
        self.assertTrue(get_user_model().objects.filter(pk=self.student.pk).exists())

    def test_anonymous_denied(self):
        self.client.logout()
        self.assertEqual(self.client.post(self.url, {'password': 'TestPass123!'}).status_code, 302)
        self.assertTrue(get_user_model().objects.filter(pk=self.student.pk).exists())

    def test_staff_denied(self):
        self.client.force_login(self.admin)
        self.assertEqual(self.client.post(self.url, {'password': 'TestPass123!'}).status_code, 403)
        self.assertTrue(get_user_model().objects.filter(pk=self.admin.pk).exists())

    def test_csrf_required(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.student)
        self.assertEqual(client.post(self.url, {'password': 'TestPass123!'}).status_code, 403)
        self.assertTrue(get_user_model().objects.filter(pk=self.student.pk).exists())

    def test_delete_cascades_and_preserves_other_user(self):
        response = self.client.post(self.url, {'password': 'TestPass123!', 'user_id': self.other.pk})
        self.assertRedirects(response, reverse('home'), fetch_redirect_response=False)
        self.assertFalse(get_user_model().objects.filter(pk=self.student.pk).exists())
        self.assertFalse(StudentProfile.objects.filter(user_id=self.student.pk).exists())
        self.assertFalse(AssessmentAttempt.objects.filter(pk=self.attempt.pk).exists())
        self.assertFalse(AttemptAnswer.objects.filter(attempt_id=self.attempt.pk).exists())
        self.assertFalse(Recommendation.objects.filter(attempt_id=self.attempt.pk).exists())
        self.assertFalse(SavedCourse.objects.filter(student_id=self.student.pk).exists())
        self.assertTrue(SavedCourse.objects.filter(student=self.other).exists())
        self.assertTrue(Course.objects.filter(pk=self.course.pk).exists())
        self.assertTrue(QuestionOption.objects.filter(pk=self.option.pk).exists())
        self.assertNotIn('_auth_user_id', self.client.session)
