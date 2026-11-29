
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required

from accounts.models import StudentProfile
from courses.models import Course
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

def home(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    return render(request, 'core/home.html')


@login_required(login_url='/accounts/login/')
def dashboard(request):

    if request.user.is_staff:
        return redirect('admin_dashboard')

    profile = StudentProfile.objects.filter(
        user=request.user
    ).first()

    course_count = Course.objects.count()

    saved_count = SavedCourse.objects.filter(
        student=request.user
    ).count()

    completed_assessments = AssessmentAttempt.objects.filter(
        student=request.user,
        is_completed=True
    ).count()

    context = {
        'profile': profile,
        'course_count': course_count,
        'saved_count': saved_count,
        'completed_assessments': completed_assessments,
    }

    return render(
        request,
        'core/dashboard.html',
        context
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