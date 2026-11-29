from django.shortcuts import get_object_or_404, render

from accounts.decorators import student_required
from assessments.models import AssessmentAttempt

from .models import Recommendation


@student_required
def assessment_results(request, attempt_id):

    attempt = get_object_or_404(
        AssessmentAttempt,
        id=attempt_id,
        student=request.user,
        is_completed=True,
    )

    recommendations = (
        Recommendation.objects
        .filter(attempt=attempt)
        .select_related("course")
        .order_by("rank")
    )

    context = {
        "attempt": attempt,
        "recommendations": recommendations,
    }

    return render(
        request,
        "assessment/results.html",
        context,
    )