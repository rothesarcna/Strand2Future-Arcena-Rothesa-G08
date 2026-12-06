from django.urls import path

from . import views


urlpatterns = [
    path(
        "",
        views.guide_list,
        name="study_guide_list",
    ),
    path(
        "<int:course_id>/",
        views.guide_detail,
        name="study_guide_detail",
    ),
]