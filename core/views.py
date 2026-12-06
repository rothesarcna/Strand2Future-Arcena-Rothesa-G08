from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.views.decorators.http import require_safe, require_POST

from accounts.decorators import admin_required
from accounts.models import StudentProfile

from courses.models import Course, Career, Skill

from assessments.models import (
    AssessmentQuestion,
    QuestionOption,
    OptionCourseScore,
    AssessmentAttempt,
)

from recommendations.models import (
    Recommendation,
    SavedCourse,
)


@require_safe
def home(request):

    if request.user.is_authenticated:
        return redirect("dashboard")

    return render(request, "core/home.html")


@login_required
@require_safe
def dashboard(request):

    if request.user.is_staff:
        return redirect("admin_dashboard")

    student_profile = StudentProfile.objects.filter(
        user=request.user
    ).first()

    attempts = AssessmentAttempt.objects.filter(
        student=request.user
    )

    completed_attempts = attempts.filter(
        is_completed=True
    )

    draft_attempt = attempts.filter(
        is_completed=False
    ).order_by("-started_at").first()

    latest_attempt = completed_attempts.order_by(
        "-completed_at"
    ).first()

    latest_recommendations = Recommendation.objects.none()

    if latest_attempt:

        latest_recommendations = (
            Recommendation.objects
            .filter(attempt=latest_attempt)
            .select_related("course")
            .order_by("rank")[:3]
        )

    saved_courses = SavedCourse.objects.filter(
        student=request.user
    )

    recent_saved_courses = (
        saved_courses
        .select_related("course")
        .order_by("-saved_at")[:3]
    )

    context = {
        "student_profile": student_profile,
        "total_courses": Course.objects.filter(is_active=True).count(),
        "saved_courses_count": saved_courses.count(),
        "completed_assessments": completed_attempts.count(),
        "draft_attempt": draft_attempt,
        "latest_attempt": latest_attempt,
        "latest_recommendations": latest_recommendations,
        "recent_saved_courses": recent_saved_courses,
    }

    return render(
        request,
        "core/dashboard.html",
        context,
    )


@admin_required
@require_safe
def admin_dashboard(request):

    User = get_user_model()

    question_counts = AssessmentQuestion.objects.aggregate(
        total=Count("id"),
        active=Count(
            "id",
            filter=Q(is_active=True),
        ),
    )

    assessment_counts = AssessmentAttempt.objects.aggregate(
        total=Count("id"),
        completed=Count(
            "id",
            filter=Q(is_completed=True),
        ),
        drafts=Count(
            "id",
            filter=Q(is_completed=False),
        ),
    )

    context = {

        "total_students": User.objects.filter(
            is_staff=False,
            is_superuser=False,
        ).count(),

        "total_courses": Course.objects.count(),
        "active_courses": Course.objects.filter(is_active=True).count(),
        "inactive_courses": Course.objects.filter(is_active=False).count(),
        "managed_courses": Course.objects.order_by("name") if request.user.has_perm("courses.change_course") else Course.objects.none(),

        "total_careers": Career.objects.count(),

        "total_skills": Skill.objects.count(),

        "total_questions": question_counts["total"],

        "active_questions": question_counts["active"],

        "total_options": QuestionOption.objects.count(),

        "total_scoring_rules": OptionCourseScore.objects.count(),

        "total_assessments": assessment_counts["total"],

        "completed_assessments": assessment_counts["completed"],

        "draft_assessments": assessment_counts["drafts"],

        "total_recommendations": Recommendation.objects.count(),

        "total_saved_courses": SavedCourse.objects.count(),

        "recent_assessments": (
            AssessmentAttempt.objects
            .select_related("student")
            .order_by("-started_at")[:5]
        ),

    }

    return render(
        request,
        "core/admin_dashboard.html",
        context,
    )

@admin_required
@require_POST
def set_course_status(request, course_id):
    if not request.user.has_perm("courses.change_course"):
        raise PermissionDenied
    action = request.POST.get("action")
    if action not in ("activate", "deactivate"):
        from django.http import HttpResponseBadRequest
        return HttpResponseBadRequest("Invalid course action.")
    course = get_object_or_404(Course, pk=course_id)
    Course.objects.filter(pk=course.pk).update(is_active=(action == "activate"))
    messages.success(request, f"{course.name} is now {'active' if action == 'activate' else 'inactive'}.")
    return redirect("admin_dashboard")
