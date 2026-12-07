from django.contrib import admin
from django.urls import path, include


admin.site.site_header = "Strand2Future Administration"

admin.site.site_title = "Strand2Future Admin"

admin.site.index_title = "System Management"


urlpatterns = [
    path("admin/", admin.site.urls),

    path("", include("core.urls")),

    path("accounts/", include("accounts.urls")),

    path("courses/", include("courses.urls")),

    path("assessment/", include("assessments.urls")),

    path(
        "recommendations/",
        include("recommendations.urls"),
    ),

    path(
        "study-guide/",
        include("studyguide.urls"),
    ),
]


# ==========================================
# CUSTOM ERROR HANDLERS
# ==========================================

handler403 = "core.error_views.permission_denied"

handler404 = "core.error_views.page_not_found"

handler500 = "core.error_views.server_error"