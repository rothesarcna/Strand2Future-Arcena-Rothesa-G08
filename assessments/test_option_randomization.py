from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from .forms import AssessmentForm
from .models import AssessmentAttempt, AssessmentQuestion, QuestionOption, AttemptAnswer, OptionCourseScore
from courses.models import Course


class OptionRandomizationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.student = get_user_model().objects.create_user(username='shuffle_student')
        cls.attempt = AssessmentAttempt.objects.create(student=cls.student)
        cls.questions = [AssessmentQuestion.objects.create(question_text=f'Question {i}', category='Interest', order=i, is_active=True) for i in range(1, 4)]
        cls.options = [[QuestionOption.objects.create(question=q, option_text=f'Option {i}') for i in range(5)] for q in cls.questions]

    def form(self, attempt=None, **kwargs):
        return AssessmentForm(questions=self.questions, attempt=attempt or self.attempt, **kwargs)

    def order(self, form, question):
        return [int(str(value)) for value, label in form.fields[f'question_{question.pk}'].choices]

    def test_all_options_preserved(self):
        for q, options in zip(self.questions, self.options):
            self.assertCountEqual(self.order(self.form(), q), [o.pk for o in options])

    def test_stable_order(self):
        for q in self.questions:
            self.assertEqual(self.order(self.form(), q), self.order(self.form(), q))

    def test_order_varies_across_attempts(self):
        q = self.questions[0]
        attempts = [AssessmentAttempt.objects.create(student=self.student) for _ in range(12)]
        orders = {tuple(self.order(self.form(a), q)) for a in attempts}
        self.assertGreater(len(orders), 1)

    def test_saved_selection_preserved(self):
        q, option = self.questions[0], self.options[0][2]
        before = self.order(self.form(), q)
        AttemptAnswer.objects.create(attempt=self.attempt, question=q, selected_option=option)
        form = self.form()
        self.assertEqual(form.fields[f'question_{q.pk}'].initial, option.pk)
        self.assertEqual(before, self.order(form, q))

    def test_cross_question_option_rejected(self):
        q = self.questions[0]
        form = self.form(data={f'question_{q.pk}': self.options[1][0].pk})
        self.assertFalse(form.is_valid())
        self.assertIn(f'question_{q.pk}', form.errors)

    def test_submission_scores_selected_ids(self):
        selected = [options[2] for options in self.options]
        courses = [Course.objects.create(name=f'Course {i}', abbreviation=f'C{i}', duration_years=4) for i in range(1, 4)]
        for option in selected:
            for i, course in enumerate(courses, 1):
                OptionCourseScore.objects.create(option=option, course=course, score=i)
        self.client.force_login(self.student)
        data = {f'question_{q.pk}': option.pk for q, option in zip(self.questions, selected)}
        data['action'] = 'submit'
        response = self.client.post(reverse('assessment_take', args=[self.attempt.pk]), data)
        self.assertEqual(response.status_code, 302)
        self.attempt.refresh_from_db()
        self.assertTrue(self.attempt.is_completed)
        self.assertEqual(list(self.attempt.recommendations.values_list('course_id', 'score')), [(courses[2].pk, 9), (courses[1].pk, 6), (courses[0].pk, 3)])
