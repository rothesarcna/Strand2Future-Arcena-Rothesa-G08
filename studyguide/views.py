from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, render
from django.views.decorators.http import require_safe

from accounts.decorators import student_required
from courses.models import Course


@student_required
@require_safe
def guide_list(request):
    search_query = request.GET.get("q", "").strip()

    courses = Course.objects.filter(is_active=True).annotate(
        topic_count=Count("study_topics", distinct=True),
        before_college_count=Count(
            "study_topics",
            filter=Q(study_topics__stage="Before College"),
            distinct=True,
        ),
        during_college_count=Count(
            "study_topics",
            filter=Q(study_topics__stage="During College"),
            distinct=True,
        ),
    ).order_by("name")

    total_courses = courses.count()

    available_guides = courses.filter(
        topic_count__gt=0
    ).count()

    if search_query:
        courses = courses.filter(
            Q(name__icontains=search_query)
            | Q(abbreviation__icontains=search_query)
            | Q(description__icontains=search_query)
        )

    context = {
        "courses": courses,
        "search_query": search_query,
        "total_courses": total_courses,
        "available_guides": available_guides,
        "result_count": courses.count(),
    }

    return render(
        request,
        "studyguide/guide_list.html",
        context,
    )


@student_required
@require_safe
def guide_detail(request, course_id):
    course = get_object_or_404(
        Course,
        pk=course_id,
    )

    topics = list(
        course.study_topics.all().order_by(
            "order",
            "title",
            "id",
        )
    )

    before_college_topics = [
        topic
        for topic in topics
        if topic.stage == "Before College"
    ]

    during_college_topics = [
        topic
        for topic in topics
        if topic.stage == "During College"
    ]

    year_groups = {}

    for topic in during_college_topics:
        year_groups.setdefault(
            topic.year_level,
            [],
        ).append(topic)

    context = {
        "course": course,
        "topics": topics,
        "topic_count": len(topics),
        "before_college_topics": before_college_topics,
        "during_college_topics": during_college_topics,
        "year_groups": sorted(year_groups.items()),
    }

    return render(
        request,
        "studyguide/guide_detail.html",
        context,
    )