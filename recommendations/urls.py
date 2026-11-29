from django.urls import path
from . import views


urlpatterns = [

    path(
        "saved/",
        views.saved_courses,
        name="saved_courses",
    ),

    path(
        "save/<int:course_id>/",
        views.save_course,
        name="save_course",
    ),

    path(
        "remove/<int:course_id>/",
        views.remove_saved_course,
        name="remove_saved_course",
    ),

    path(
        "<int:attempt_id>/",
        views.assessment_results,
        name="assessment_results",
    ),

]