from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


class AssessmentQuestion(models.Model):
    question_text = models.TextField()
    category = models.CharField(max_length=100)
    order = models.PositiveIntegerField(default=1)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.question_text


class QuestionOption(models.Model):
    question = models.ForeignKey(
        AssessmentQuestion,
        on_delete=models.CASCADE,
        related_name="options",
    )

    option_text = models.CharField(max_length=255)

    def __str__(self):
        return self.option_text


class OptionCourseScore(models.Model):
    option = models.ForeignKey(
        QuestionOption,
        on_delete=models.CASCADE,
        related_name="course_scores",
    )

    course = models.ForeignKey(
        "courses.Course",
        on_delete=models.CASCADE,
        related_name="option_scores",
    )

    score = models.PositiveSmallIntegerField(default=0)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["option", "course"],
                name="unique_option_course_score",
            )
        ]

    def __str__(self):
        return f"{self.option} - {self.course}: {self.score}"


class AssessmentAttempt(models.Model):
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="assessment_attempts",
    )

    started_at = models.DateTimeField(auto_now_add=True)

    completed_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    is_completed = models.BooleanField(default=False)

    configuration_signature = models.CharField(
        max_length=64,
        blank=True,
        default="",
        editable=False,
    )

    def clean(self):
        super().clean()

        if self.is_completed and self.completed_at is None:
            raise ValidationError({
                "completed_at":
                    "Completed assessments require a completion date."
            })

        if not self.is_completed and self.completed_at is not None:
            raise ValidationError({
                "completed_at":
                    "Unfinished assessments cannot have a completion date."
            })

        if (
            self.started_at
            and self.completed_at
            and self.completed_at < self.started_at
        ):
            raise ValidationError({
                "completed_at":
                    "Completion cannot occur before the assessment starts."
            })

    def __str__(self):
        return f"{self.student.username} - Attempt {self.id}"


class AttemptAnswer(models.Model):
    attempt = models.ForeignKey(
        AssessmentAttempt,
        on_delete=models.CASCADE,
        related_name="answers",
    )

    question = models.ForeignKey(
        AssessmentQuestion,
        on_delete=models.PROTECT,
    )

    selected_option = models.ForeignKey(
        QuestionOption,
        on_delete=models.PROTECT,
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["attempt", "question"],
                name="unique_attempt_question",
            )
        ]

    def clean(self):
        super().clean()

        if self.question_id and self.selected_option_id:

            valid_option = QuestionOption.objects.filter(
                pk=self.selected_option_id,
                question_id=self.question_id,
            ).exists()

            if not valid_option:
                raise ValidationError({
                    "selected_option":
                        "The selected option must belong to the question."
                })

    def __str__(self):
        return f"{self.attempt} - {self.question}"