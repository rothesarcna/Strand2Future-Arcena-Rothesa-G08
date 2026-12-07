from django.shortcuts import render, get_object_or_404
from django.db.models import Q
from django.views.decorators.http import require_safe

from .models import Course
from recommendations.models import SavedCourse


# ==========================================
# COURSE CATALOG
# ==========================================

@require_safe
def course_list(request):

    search_query = request.GET.get("q", "").strip()

    courses = Course.objects.filter(is_active=True).order_by("name")

    if search_query:

        courses = courses.filter(
            Q(name__icontains=search_query)
            | Q(abbreviation__icontains=search_query)
            | Q(description__icontains=search_query)
        )

    context = {
        "courses": courses,
        "search_query": search_query,
    }

    return render(
        request,
        "courses/course_list.html",
        context,
    )


# ==========================================
# COURSE DETAILS
# ==========================================

@require_safe
def course_detail(request, course_id):

    course = get_object_or_404(
        Course.objects.prefetch_related(
            "subjects",
            "careers",
            "skills",
        ),
        id=course_id,
    )

    is_saved = False

    if (
        request.user.is_authenticated
        and request.user.is_active
        and not request.user.is_staff
        and not request.user.is_superuser
    ):

        is_saved = SavedCourse.objects.filter(
            student=request.user,
            course=course,
        ).exists()

    context = {
        "course": course,
        "is_saved": is_saved,
    }

    return render(
        request,
        "courses/course_detail.html",
        context,
    )