
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('admin-dashboard/courses/<int:course_id>/status/', views.set_course_status, name='set_course_status'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
]
