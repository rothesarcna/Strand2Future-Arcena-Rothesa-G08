from django.urls import path
from . import views


urlpatterns = [

    path(
        "",
        views.assessment_start,
        name="assessment_start",
    ),

    path(
        "history/",
        views.assessment_history,
        name="assessment_history",
    ),

    path(
        "<int:attempt_id>/",
        views.assessment_take,
        name="assessment_take",
    ),

    path(
        "<int:attempt_id>/delete/",
        views.assessment_delete,
        name="assessment_delete",
    ),

]