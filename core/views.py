
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required

from accounts.models import StudentProfile
from recommendations.models import SavedCourse
from assessments.models import AssessmentAttempt

from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied
from django.contrib.auth.decorators import login_required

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

from accounts.decorators import admin_required

from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required


from recommendations.models import Recommendation, SavedCourse

def home(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    return render(request, 'core/home.html')


@login_required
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

        "total_courses": Course.objects.count(),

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
def admin_dashboard(request):

    if not request.user.is_staff:
        raise PermissionDenied(
            "Administrator access is required."
        )

    User = get_user_model()

    context = {

        "total_students": User.objects.filter(
            is_staff=False,
            is_superuser=False,
        ).count(),

        "total_courses": Course.objects.count(),

        "total_careers": Career.objects.count(),

        "total_skills": Skill.objects.count(),

        "total_questions": AssessmentQuestion.objects.count(),

        "active_questions": AssessmentQuestion.objects.filter(
            is_active=True,
        ).count(),

        "total_options": QuestionOption.objects.count(),

        "total_scoring_rules": OptionCourseScore.objects.count(),

        "total_assessments": AssessmentAttempt.objects.count(),

        "completed_assessments": AssessmentAttempt.objects.filter(
            is_completed=True,
        ).count(),

        "draft_assessments": AssessmentAttempt.objects.filter(
            is_completed=False,
        ).count(),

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