from django.contrib.auth.models import User
from django.db import IntegrityError, transaction
from django.test import TestCase
from .models import AssessmentQuestion, QuestionOption, AssessmentAttempt, AttemptAnswer
from .admin import QuestionOptionFormSet
from django.forms import inlineformset_factory


class AnswerIntegrityTests(TestCase):
    def setUp(self):
        self.q = AssessmentQuestion.objects.create(question_text="First", category="Interest")
        self.other = AssessmentQuestion.objects.create(question_text="Second", category="Interest")
        self.option = QuestionOption.objects.create(question=self.q, option_text="Yes")
        self.wrong = QuestionOption.objects.create(question=self.other, option_text="No")
        self.attempt = AssessmentAttempt.objects.create(student=User.objects.create_user(username="student"))

    def test_mismatched_insert(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            AttemptAnswer.objects.create(attempt=self.attempt, question=self.q, selected_option=self.wrong)

    def test_mismatched_update(self):
        answer = AttemptAnswer.objects.create(attempt=self.attempt, question=self.q, selected_option=self.option)
        with self.assertRaises(IntegrityError), transaction.atomic():
            AttemptAnswer.objects.filter(pk=answer.pk).update(selected_option=self.wrong)

    def test_referenced_option_cannot_move(self):
        AttemptAnswer.objects.create(attempt=self.attempt, question=self.q, selected_option=self.option)
        with self.assertRaises(IntegrityError), transaction.atomic():
            QuestionOption.objects.filter(pk=self.option.pk).update(question=self.other)

    def test_minimum_options_formset(self):
        FormSet = inlineformset_factory(AssessmentQuestion, QuestionOption, formset=QuestionOptionFormSet, fields=["option_text"], extra=0)
        data = {"options-TOTAL_FORMS": "1", "options-INITIAL_FORMS": "1", "options-0-id": str(self.option.pk), "options-0-option_text": "Yes"}
        self.assertFalse(FormSet(data, instance=self.q).is_valid())
