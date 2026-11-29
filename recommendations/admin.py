from django.contrib import admin

from .models import Recommendation, SavedCourse


@admin.register(Recommendation)
class RecommendationAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "get_student",
        "course",
        "rank",
        "score",
    )

    list_filter = (
        "course",
        "rank",
    )

    search_fields = (
        "attempt__student__username",
        "attempt__student__email",
        "course__name",
    )

    readonly_fields = (
        "attempt",
        "course",
        "score",
        "rank",
        "explanation",
    )

    ordering = (
        "-attempt_id",
        "rank",
    )

    @admin.display(description="Student")
    def get_student(self, obj):
        return obj.attempt.student.username

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(SavedCourse)
class SavedCourseAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "student",
        "course",
        "saved_at",
    )

    list_filter = (
        "course",
        "saved_at",
    )

    search_fields = (
        "student__username",
        "course__name",
    )

    readonly_fields = (
        "student",
        "course",
        "saved_at",
    )

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False