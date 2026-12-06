from collections import defaultdict

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from assessments.configuration import get_assessment_signature
from assessments.models import (
    AssessmentAttempt,
    AssessmentQuestion,
    OptionCourseScore,
)

from .models import Recommendation


@transaction.atomic
def generate_recommendations(attempt):

    attempt = AssessmentAttempt.objects.select_for_update().get(
        pk=attempt.pk
    )

    if attempt.is_completed:
        return attempt.recommendations.all()

    current_signature = get_assessment_signature()

    if (
        attempt.configuration_signature
        and attempt.configuration_signature != current_signature
    ):
        raise ValidationError(
            "The assessment configuration has changed. "
            "Please start a new assessment."
        )

    questions = AssessmentQuestion.objects.filter(
        is_active=True
    )

    question_ids = set(
        questions.values_list("id", flat=True)
    )

    answers = list(
        attempt.answers.filter(
            question_id__in=question_ids
        ).select_related(
            "selected_option",
            "question",
        )
    )

    answered_ids = {
        answer.question_id for answer in answers
    }

    if not question_ids:
        raise ValidationError(
            "No active assessment questions are available."
        )

    if question_ids != answered_ids:
        raise ValidationError(
            "Please answer all assessment questions."
        )

    for answer in answers:

        if (
            answer.selected_option.question_id
            != answer.question_id
        ):
            raise ValidationError(
                "An invalid answer was selected."
            )

    selected_option_ids = [
        answer.selected_option_id for answer in answers
    ]

    scoring_rules = OptionCourseScore.objects.filter(
        option_id__in=selected_option_ids,
        course__is_active=True
    ).select_related("course")

    course_scores = defaultdict(int)
    course_matches = defaultdict(int)
    courses = {}

    for rule in scoring_rules:

        if rule.score <= 0:
            continue

        course_id = rule.course_id

        course_scores[course_id] += rule.score
        course_matches[course_id] += 1
        courses[course_id] = rule.course

    if len(course_scores) < 3:
        raise ValidationError(
            "Insufficient scoring rules to generate "
            "three course recommendations."
        )

    ranked_courses = sorted(
        course_scores.keys(),
        key=lambda course_id: (
            -course_scores[course_id],
            -course_matches[course_id],
            courses[course_id].name,
            course_id,
        ),
    )

    Recommendation.objects.filter(
        attempt=attempt
    ).delete()

    recommendations = []

    for rank, course_id in enumerate(
        ranked_courses[:3],
        start=1,
    ):

        course = courses[course_id]
        score = course_scores[course_id]
        matches = course_matches[course_id]

        recommendation = Recommendation.objects.create(
            attempt=attempt,
            course=course,
            score=score,
            rank=rank,
            explanation=(
                f"{course.name} matched {matches} of your "
                f"selected answers and received a total "
                f"assessment score of {score}."
            ),
        )

        recommendations.append(recommendation)

    if get_assessment_signature() != current_signature:
        raise ValidationError(
            "The assessment configuration changed "
            "during recommendation generation. "
            "Please start a new assessment."
        )

    attempt.configuration_signature = current_signature
    attempt.is_completed = True
    attempt.completed_at = timezone.now()

    attempt.save(
        update_fields=[
            "configuration_signature",
            "is_completed",
            "completed_at",
        ]
    )

    return recommendations