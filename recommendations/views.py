from django.contrib import messages
from django.db import transaction
from django.shortcuts import (
    get_object_or_404,
    render,
    redirect,
)
from django.views.decorators.http import (
    require_POST,
    require_safe,
)
from django.utils.http import (
    url_has_allowed_host_and_scheme,
)

from accounts.decorators import student_required
from assessments.models import AssessmentAttempt
from courses.models import Course

from .models import Recommendation, SavedCourse


# ==========================================
# ASSESSMENT RESULTS
# ==========================================

@student_required
@require_safe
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

    saved_course_ids = set(
        SavedCourse.objects.filter(
            student=request.user
        ).values_list("course_id", flat=True)
    )

    context = {
        "attempt": attempt,
        "recommendations": recommendations,
        "saved_course_ids": saved_course_ids,
    }

    return render(
        request,
        "assessment/results.html",
        context,
    )


# ==========================================
# SAVED COURSES
# ==========================================

@student_required
@require_safe
def saved_courses(request):

    courses = (
        SavedCourse.objects
        .filter(student=request.user)
        .select_related("course")
        .order_by("-saved_at")
    )

    context = {
        "saved_courses": courses,
        "total_saved": courses.count(),
    }

    return render(
        request,
        "recommendations/saved_courses.html",
        context,
    )


# ==========================================
# SAVE COURSE
# ==========================================

@student_required
@require_POST
@transaction.atomic
def save_course(request, course_id):

    course = get_object_or_404(
        Course.objects.select_for_update(),
        id=course_id,
    )

    if not course.is_active:
        messages.error(request, "This course is inactive and cannot be newly saved.")
        return redirect_after_action(request)

    saved, created = SavedCourse.objects.get_or_create(
        student=request.user,
        course=course,
    )

    if created:

        messages.success(
            request,
            f"{course.name} was added to your saved courses."
        )

    else:

        messages.info(
            request,
            "This course is already saved."
        )

    return redirect_after_action(request)


# ==========================================
# REMOVE SAVED COURSE
# ==========================================

@student_required
@require_POST
def remove_saved_course(request, course_id):

    course = get_object_or_404(
        Course,
        id=course_id,
    )

    deleted_count, _ = SavedCourse.objects.filter(
        student=request.user,
        course=course,
    ).delete()

    if deleted_count:

        messages.success(
            request,
            f"{course.name} was removed from your saved courses."
        )

    else:

        messages.info(
            request,
            "This course is not in your saved courses."
        )

    return redirect_after_action(request)


# ==========================================
# SAFE REDIRECTION
# ==========================================

def redirect_after_action(request):

    next_url = request.POST.get("next")

    if next_url and url_has_allowed_host_and_scheme(
        url=next_url,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):

        return redirect(next_url)

    return redirect("saved_courses")