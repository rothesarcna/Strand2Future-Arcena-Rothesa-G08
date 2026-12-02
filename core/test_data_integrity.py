from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.utils import timezone

from assessments.models import (
    AssessmentAttempt,
    AssessmentQuestion,
    QuestionOption,
    AttemptAnswer,
    OptionCourseScore,
)

from courses.models import Course

from recommendations.models import (
    Recommendation,
    SavedCourse,
)


User = get_user_model()


class DataIntegrityTests(TestCase):

    @classmethod
    def setUpTestData(cls):

        cls.student = User.objects.create_user(
            username="integrity_student",
            password="IntegrityTest2026!",
        )

        cls.other_student = User.objects.create_user(
            username="integrity_other",
            password="IntegrityTest2026!",
        )

        cls.course1 = Course.objects.create(
            name="Information Technology",
            abbreviation="BSIT",
            description="Technology and information systems.",
        )

        cls.course2 = Course.objects.create(
            name="Computer Science",
            abbreviation="BSCS",
            description="Computing and software development.",
        )

        cls.question1 = AssessmentQuestion.objects.create(
            question_text="Do you enjoy programming?",
            category="Technology",
            order=1,
        )

        cls.question2 = AssessmentQuestion.objects.create(
            question_text="Do you enjoy solving problems?",
            category="Analytical",
            order=2,
        )

        cls.option1 = QuestionOption.objects.create(
            question=cls.question1,
            option_text="Yes",
        )

        cls.option2 = QuestionOption.objects.create(
            question=cls.question2,
            option_text="Yes",
        )

        cls.attempt = AssessmentAttempt.objects.create(
            student=cls.student,
        )

    def test_duplicate_recommendation_course_rejected(self):

        Recommendation.objects.create(
            attempt=self.attempt,
            course=self.course1,
            score=10,
            rank=1,
        )

        with self.assertRaises(IntegrityError):
            with transaction.atomic():

                Recommendation.objects.create(
                    attempt=self.attempt,
                    course=self.course1,
                    score=8,
                    rank=2,
                )

    def test_duplicate_recommendation_rank_rejected(self):

        Recommendation.objects.create(
            attempt=self.attempt,
            course=self.course1,
            score=10,
            rank=1,
        )

        with self.assertRaises(IntegrityError):
            with transaction.atomic():

                Recommendation.objects.create(
                    attempt=self.attempt,
                    course=self.course2,
                    score=8,
                    rank=1,
                )

    def test_zero_recommendation_rank_rejected(self):

        with self.assertRaises(IntegrityError):
            with transaction.atomic():

                Recommendation.objects.create(
                    attempt=self.attempt,
                    course=self.course1,
                    score=10,
                    rank=0,
                )

    def test_valid_recommendation_ranks_allowed(self):

        Recommendation.objects.create(
            attempt=self.attempt,
            course=self.course1,
            score=10,
            rank=1,
        )

        Recommendation.objects.create(
            attempt=self.attempt,
            course=self.course2,
            score=8,
            rank=2,
        )

        self.assertEqual(
            self.attempt.recommendations.count(),
            2,
        )

    def test_duplicate_saved_course_rejected(self):

        SavedCourse.objects.create(
            student=self.student,
            course=self.course1,
        )

        with self.assertRaises(IntegrityError):
            with transaction.atomic():

                SavedCourse.objects.create(
                    student=self.student,
                    course=self.course1,
                )

    def test_different_students_can_save_same_course(self):

        SavedCourse.objects.create(
            student=self.student,
            course=self.course1,
        )

        SavedCourse.objects.create(
            student=self.other_student,
            course=self.course1,
        )

        self.assertEqual(
            SavedCourse.objects.filter(
                course=self.course1
            ).count(),
            2,
        )

    def test_duplicate_assessment_answer_rejected(self):

        AttemptAnswer.objects.create(
            attempt=self.attempt,
            question=self.question1,
            selected_option=self.option1,
        )

        with self.assertRaises(IntegrityError):
            with transaction.atomic():

                AttemptAnswer.objects.create(
                    attempt=self.attempt,
                    question=self.question1,
                    selected_option=self.option1,
                )

    def test_option_must_belong_to_question(self):

        answer = AttemptAnswer(
            attempt=self.attempt,
            question=self.question1,
            selected_option=self.option2,
        )

        with self.assertRaises(ValidationError):

            answer.full_clean()

    def test_completed_attempt_requires_timestamp(self):

        self.attempt.is_completed = True
        self.attempt.completed_at = None

        with self.assertRaises(ValidationError):

            self.attempt.full_clean()

    def test_draft_cannot_have_completion_timestamp(self):

        self.attempt.is_completed = False
        self.attempt.completed_at = timezone.now()

        with self.assertRaises(ValidationError):

            self.attempt.full_clean()

    def test_duplicate_scoring_rule_rejected(self):

        OptionCourseScore.objects.create(
            option=self.option1,
            course=self.course1,
            score=5,
        )

        with self.assertRaises(IntegrityError):
            with transaction.atomic():

                OptionCourseScore.objects.create(
                    option=self.option1,
                    course=self.course1,
                    score=10,
                )

    def test_attempt_deletion_cascades_related_records(self):

        AttemptAnswer.objects.create(
            attempt=self.attempt,
            question=self.question1,
            selected_option=self.option1,
        )

        Recommendation.objects.create(
            attempt=self.attempt,
            course=self.course1,
            score=10,
            rank=1,
        )

        attempt_id = self.attempt.id

        self.attempt.delete()

        self.assertFalse(
            AttemptAnswer.objects.filter(
                attempt_id=attempt_id
            ).exists()
        )

        self.assertFalse(
            Recommendation.objects.filter(
                attempt_id=attempt_id
            ).exists()
        )