import hashlib
import json

from .models import (
    AssessmentQuestion,
    QuestionOption,
    OptionCourseScore,
)


def get_assessment_signature():
    """
    Generate a deterministic fingerprint of the current
    assessment questions, options, and scoring rules.

    A configuration change produces a different signature.
    """

    questions = list(
        AssessmentQuestion.objects.filter(
            is_active=True
        ).order_by("id").values(
            "id",
            "question_text",
            "category",
            "order",
        )
    )

    question_ids = [
        question["id"] for question in questions
    ]

    options = list(
        QuestionOption.objects.filter(
            question_id__in=question_ids
        ).order_by("id").values(
            "id",
            "question_id",
            "option_text",
        )
    )

    option_ids = [
        option["id"] for option in options
    ]

    scoring_rules = list(
        OptionCourseScore.objects.filter(
            option_id__in=option_ids,
        course__is_active=True
        ).order_by("id").values(
            "option_id",
            "course_id",
            "score",
        )
    )

    configuration = {
        "questions": questions,
        "options": options,
        "scoring_rules": scoring_rules,
    }

    serialized = json.dumps(
        configuration,
        sort_keys=True,
        ensure_ascii=False,
    )

    return hashlib.sha256(
        serialized.encode("utf-8")
    ).hexdigest()