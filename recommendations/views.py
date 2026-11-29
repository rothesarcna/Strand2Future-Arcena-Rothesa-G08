from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, render

from assessments.models import AssessmentAttempt
from .models import Recommendation


@login_required
def assessment_results(request, attempt_id):

    if request.user.is_staff:
        raise PermissionDenied(
            "This page is only available to students."
        )

    attempt = get_object_or_404(
        AssessmentAttempt,
        id=attempt_id,
        student=request.user,
        is_completed=True,
    )

    recommendations = Recommendation.objects.filter(
        attempt=attempt
    ).select_related("course").order_by("rank")

    context = {
        "attempt": attempt,
        "recommendations": recommendations,
    }

    return render(
        request,
        "assessment/results.html",
        context,
    )