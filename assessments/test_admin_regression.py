from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from .models import AssessmentQuestion, QuestionOption


class AdminQuestionRegressionTests(TestCase):
    def setUp(self):
        self.client.force_login(User.objects.create_superuser(username="questionadmin", password="TestPass123!"))
        self.url = reverse("admin:assessments_assessmentquestion_add")

    def data(self, count):
        data = {"question_text": "New question", "category": "Interest", "order": "1", "is_active": "on", "options-TOTAL_FORMS": str(count), "options-INITIAL_FORMS": "0", "options-MIN_NUM_FORMS": "2", "options-MAX_NUM_FORMS": "1000", "_save": "Save"}
        for i in range(count):
            data[f"options-{i}-option_text"] = f"Option {i}"
        return data

    def test_admin_rejects_one_option(self):
        response = self.client.post(self.url, self.data(1))
        self.assertEqual(response.status_code, 200)
        self.assertFalse(AssessmentQuestion.objects.filter(question_text="New question").exists())

    def test_admin_accepts_two_options(self):
        response = self.client.post(self.url, self.data(2))
        self.assertEqual(response.status_code, 302)
        question = AssessmentQuestion.objects.get(question_text="New question")
        self.assertEqual(question.options.count(), 2)
