from django.contrib import admin

from .models import StudyTopic


@admin.register(StudyTopic)
class StudyTopicAdmin(admin.ModelAdmin):

    list_display = (
        "title",
        "course",
        "stage",
        "year_level",
        "order",
        "has_resource",
    )

    list_filter = (
        "stage",
        "course",
        "year_level",
    )

    search_fields = (
        "title",
        "description",
        "learning_objectives",
        "course__name",
        "course__abbreviation",
        "resource_title",
    )

    list_select_related = ("course",)

    list_per_page = 25

    ordering = (
        "course__name",
        "order",
        "title",
    )

    fieldsets = (
        (
            "Topic Information",
            {
                "fields": (
                    "course",
                    "title",
                    "description",
                    "learning_objectives",
                )
            },
        ),
        (
            "Preparation Stage",
            {
                "fields": (
                    "stage",
                    "year_level",
                    "order",
                )
            },
        ),
        (
            "Learning Resource",
            {
                "fields": (
                    "resource_title",
                    "resource_url",
                )
            },
        ),
    )

    @admin.display(
        boolean=True,
        description="Learning resource",
    )
    def has_resource(self, obj):
        return bool(obj.resource_url)