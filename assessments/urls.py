
from django.urls import path
from . import views


urlpatterns = [

    path(
        '',
        views.assessment_start,
        name='assessment_start'
    ),

    path(
        '<int:attempt_id>/',
        views.assessment_take,
        name='assessment_take'
    ),

]
