from django.contrib import messages
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Count
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_http_methods

from accounts.decorators import student_required
from recommendations.services import generate_recommendations

from .forms import AssessmentForm
from .models import (
    AssessmentQuestion,
    AssessmentAttempt,
    AttemptAnswer,
)


def get_active_questions():
    return AssessmentQuestion.objects.filter(
        is_active=True
    ).order_by("order", "id")


# ==========================================
# START ASSESSMENT
# ==========================================

@student_required
@require_http_methods(["GET", "POST"])
def assessment_start(request):

    questions = get_active_questions()

    existing_attempt = AssessmentAttempt.objects.filter(
        student=request.user,
        is_completed=False,
    ).order_by("-started_at").first()

    if request.method == "POST":

        if existing_attempt:
            return redirect(
                "assessment_take",
                attempt_id=existing_attempt.id,
            )

        if not questions.exists():
            messages.error(
                request,
                "No assessment questions are available yet.",
            )
            return redirect("assessment_start")

        if any(
            question.options.count() < 2
            for question in questions
        ):
            messages.error(
                request,
                "The assessment is not ready. "
                "Please contact the administrator.",
            )
            return redirect("assessment_start")

        attempt = AssessmentAttempt.objects.create(
            student=request.user
        )

        messages.success(
            request,
            "Your assessment has been started.",
        )

        return redirect(
            "assessment_take",
            attempt_id=attempt.id,
        )

    return render(
        request,
        "assessment/start.html",
        {
            "question_count": questions.count(),
            "existing_attempt": existing_attempt,
        },
    )


# ==========================================
# TAKE, SAVE, AND SUBMIT ASSESSMENT
# ==========================================

@student_required
@require_http_methods(["GET", "POST"])
def assessment_take(request, attempt_id):

    attempt = get_object_or_404(
        AssessmentAttempt,
        id=attempt_id,
        student=request.user,
    )

    if attempt.is_completed:
        return redirect(
            "assessment_results",
            attempt_id=attempt.id,
        )

    questions = get_active_questions()

    if request.method == "POST":

        action = request.POST.get("action", "save")
        is_submission = action == "submit"

        form = AssessmentForm(
            request.POST,
            questions=questions,
            attempt=attempt,
            require_all=is_submission,
        )

        if form.is_valid():

            try:

                with transaction.atomic():

                    attempt = (
                        AssessmentAttempt.objects
                        .select_for_update()
                        .get(
                            id=attempt.id,
                            student=request.user,
                        )
                    )

                    if attempt.is_completed:
                        return redirect(
                            "assessment_results",
                            attempt_id=attempt.id,
                        )

                    for question in questions:

                        selected_option = form.cleaned_data.get(
                            f"question_{question.id}"
                        )

                        if selected_option:

                            AttemptAnswer.objects.update_or_create(
                                attempt=attempt,
                                question=question,
                                defaults={
                                    "selected_option": selected_option
                                },
                            )

                        else:

                            AttemptAnswer.objects.filter(
                                attempt=attempt,
                                question=question,
                            ).delete()

                    if is_submission:
                        generate_recommendations(attempt)

                if is_submission:

                    messages.success(
                        request,
                        "Assessment completed successfully!",
                    )

                    return redirect(
                        "assessment_results",
                        attempt_id=attempt.id,
                    )

                messages.success(
                    request,
                    "Your assessment progress has been saved.",
                )

                return redirect(
                    "assessment_take",
                    attempt_id=attempt.id,
                )

            except ValidationError as error:

                form.add_error(None, error)

    else:

        form = AssessmentForm(
            questions=questions,
            attempt=attempt,
            require_all=False,
        )

    total_questions = questions.count()

    answered_count = attempt.answers.filter(
        question__in=questions
    ).count()

    progress = (
        round(answered_count / total_questions * 100)
        if total_questions
        else 0
    )

    context = {
        "attempt": attempt,
        "form": form,
        "total_questions": total_questions,
        "answered_count": answered_count,
        "progress": progress,
    }

    return render(
        request,
        "assessment/assessment.html",
        context,
    )


# ==========================================
# ASSESSMENT HISTORY
# ==========================================

@student_required
@require_http_methods(["GET"])
def assessment_history(request):

    attempts = (
        AssessmentAttempt.objects
        .filter(student=request.user)
        .annotate(
            answer_count=Count(
                "answers",
                distinct=True,
            ),
            recommendation_count=Count(
                "recommendations",
                distinct=True,
            ),
        )
        .order_by("-started_at")
    )

    context = {
        "attempts": attempts,
        "total_attempts": attempts.count(),
        "completed_attempts": attempts.filter(
            is_completed=True
        ).count(),
        "draft_attempts": attempts.filter(
            is_completed=False
        ).count(),
    }

    return render(
        request,
        "assessment/history.html",
        context,
    )


# ==========================================
# DELETE ASSESSMENT
# ==========================================

@student_required
@require_http_methods(["GET", "POST"])
def assessment_delete(request, attempt_id):

    attempt = get_object_or_404(
        AssessmentAttempt,
        id=attempt_id,
        student=request.user,
    )

    if request.method == "POST":

        attempt.delete()

        messages.success(
            request,
            "Assessment record deleted successfully.",
        )

        return redirect("assessment_history")

    return render(
        request,
        "assessment/confirm_delete.html",
        {
            "attempt": attempt,
        },
    )