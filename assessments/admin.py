from django.contrib import admin
from django.forms.models import BaseInlineFormSet

from .models import (
    AssessmentQuestion,
    QuestionOption,
    OptionCourseScore,
    AssessmentAttempt,
    AttemptAnswer,
)


class QuestionOptionFormSet(BaseInlineFormSet):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.min_num = 2
        self.validate_min = True


class QuestionOptionInline(admin.TabularInline):
    formset = QuestionOptionFormSet

    model = QuestionOption
    min_num = 2
    extra = 0
    can_delete = False


@admin.register(AssessmentQuestion)
class AssessmentQuestionAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "question_text",
        "category",
        "order",
        "is_active",
    )

    list_filter = (
        "category",
        "is_active",
    )

    search_fields = (
        "question_text",
        "category",
    )

    list_editable = (
        "order",
    )

    ordering = (
        "order",
        "id",
    )

    inlines = [
        QuestionOptionInline,
    ]

    def has_delete_permission(self, request, obj=None):
        return False


class OptionCourseScoreInline(admin.TabularInline):

    model = OptionCourseScore
    extra = 0


@admin.register(QuestionOption)
class QuestionOptionAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "option_text",
        "question",
    )

    list_filter = (
        "question",
    )

    search_fields = (
        "option_text",
        "question__question_text",
    )

    inlines = [
        OptionCourseScoreInline,
    ]

    def get_readonly_fields(self, request, obj=None):
        return ("question",) if obj else ()

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(OptionCourseScore)
class OptionCourseScoreAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "option",
        "course",
        "score",
    )

    list_filter = (
        "course",
    )

    search_fields = (
        "option__option_text",
        "course__name",
    )

    list_editable = (
        "score",
    )

    ordering = (
        "course",
        "-score",
    )


class AttemptAnswerInline(admin.TabularInline):

    model = AttemptAnswer

    extra = 0
    can_delete = False

    readonly_fields = (
        "question",
        "selected_option",
    )

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(AssessmentAttempt)
class AssessmentAttemptAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "student",
        "started_at",
        "completed_at",
        "is_completed",
    )

    list_filter = (
        "is_completed",
        "started_at",
    )

    search_fields = (
        "student__username",
        "student__email",
    )

    readonly_fields = (
        "student",
        "started_at",
        "completed_at",
        "is_completed",
    )

    ordering = (
        "-started_at",
    )

    inlines = [
        AttemptAnswerInline,
    ]

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(AttemptAnswer)
class AttemptAnswerAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "attempt",
        "question",
        "selected_option",
    )

    search_fields = (
        "attempt__student__username",
        "question__question_text",
        "selected_option__option_text",
    )

    readonly_fields = (
        "attempt",
        "question",
        "selected_option",
    )

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

