from django.urls import path
from . import views


urlpatterns = [

    path(
        "<int:attempt_id>/",
        views.assessment_results,
        name="assessment_results",
    ),

]