from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models


class StudyTopic(models.Model):

    STAGE_CHOICES = [
        ("Before College", "Before College"),
        ("During College", "During College"),
    ]

    course = models.ForeignKey(
        "courses.Course",
        on_delete=models.CASCADE,
        related_name="study_topics",
    )

    title = models.CharField(max_length=150)

    description = models.TextField(blank=True)

    learning_objectives = models.TextField(blank=True)

    resource_title = models.CharField(
        max_length=200,
        blank=True,
    )

    resource_url = models.URLField(
        max_length=500,
        blank=True,
    )

    stage = models.CharField(
        max_length=20,
        choices=STAGE_CHOICES,
        default="Before College",
    )

    year_level = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(1)],
    )

    order = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1)],
    )

    class Meta:
        ordering = ["order", "title", "id"]

        constraints = [
            models.UniqueConstraint(
                fields=["course", "title"],
                name="unique_course_study_topic",
            ),
            models.CheckConstraint(
                condition=models.Q(order__gte=1),
                name="study_topic_order_positive",
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(
                        stage="Before College",
                        year_level__isnull=True,
                    )
                    | models.Q(
                        stage="During College",
                        year_level__gte=1,
                        year_level__isnull=False,
                    )
                ),
                name="study_topic_valid_stage_year",
            ),
        ]

    def clean(self):
        super().clean()

        errors = {}

        if not self.title or not self.title.strip():
            errors["title"] = "Please provide a topic title."

        if self.stage == "Before College":
            if self.year_level is not None:
                errors["year_level"] = (
                    "Before-college topics must not have a year level."
                )

        elif self.stage == "During College":
            if self.year_level is None:
                errors["year_level"] = (
                    "Please provide the applicable college year level."
                )

            elif (
                self.course_id
                and self.course.duration_years
                and self.year_level > self.course.duration_years
            ):
                errors["year_level"] = (
                    "Year level cannot exceed the course duration."
                )

        if self.resource_url and not self.resource_title.strip():
            errors["resource_title"] = (
                "Please provide a title for the learning resource."
            )

        if self.resource_title.strip() and not self.resource_url:
            errors["resource_url"] = (
                "Please provide a valid learning resource URL."
            )

        if errors:
            raise ValidationError(errors)

    def __str__(self):
        return f"{self.course.name} - {self.title}"