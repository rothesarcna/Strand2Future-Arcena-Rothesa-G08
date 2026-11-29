from django.contrib import admin

from .models import (
    Course,
    Subject,
    Career,
    Skill,
    CourseCareer,
    CourseSkill,
)


class SubjectInline(admin.TabularInline):

    model = Subject
    extra = 0


class CourseCareerInline(admin.TabularInline):

    model = CourseCareer
    extra = 0


class CourseSkillInline(admin.TabularInline):

    model = CourseSkill
    extra = 0


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "name",
        "abbreviation",
        "duration_years",
    )

    search_fields = (
        "name",
        "abbreviation",
        "description",
    )

    list_filter = (
        "duration_years",
    )

    ordering = (
        "name",
    )

    inlines = [
        SubjectInline,
        CourseCareerInline,
        CourseSkillInline,
    ]

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "course",
        "__str__",
    )

    list_filter = (
        "course",
    )


@admin.register(Career)
class CareerAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "__str__",
    )


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "__str__",
    )


@admin.register(CourseCareer)
class CourseCareerAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "course",
        "career",
    )

    list_filter = (
        "course",
    )


@admin.register(CourseSkill)
class CourseSkillAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "course",
        "skill",
    )

    list_filter = (
        "course",
    )