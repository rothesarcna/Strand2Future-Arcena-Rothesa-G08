from django.test import TestCase
from django.urls import reverse

from .models import Course


class CourseCatalogTests(TestCase):

    @classmethod
    def setUpTestData(cls):

        cls.course = Course.objects.create(
            name="Bachelor of Science in Information Technology",
            abbreviation="BSIT",
            description="Study software development and technology.",
            duration_years=4,
        )

    def test_course_creation(self):

        self.assertEqual(
            Course.objects.count(),
            1
        )

        self.assertEqual(
            self.course.abbreviation,
            "BSIT"
        )

    def test_course_catalog_access(self):

        response = self.client.get(
            reverse("course_list")
        )

        self.assertEqual(response.status_code, 200)

        self.assertContains(
            response,
            self.course.name
        )

    def test_course_search_by_name(self):

        response = self.client.get(
            reverse("course_list"),
            {"q": "Information Technology"}
        )

        self.assertEqual(response.status_code, 200)

        self.assertContains(response, self.course.name)

    def test_course_search_by_abbreviation(self):

        response = self.client.get(
            reverse("course_list"),
            {"q": "BSIT"}
        )

        self.assertEqual(response.status_code, 200)

        self.assertContains(response, self.course.name)

    def test_course_search_no_match(self):

        response = self.client.get(
            reverse("course_list"),
            {"q": "Nonexistent Course"}
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.context["courses"].count(),
            0
        )

    def test_course_detail_access(self):

        response = self.client.get(
            reverse(
                "course_detail",
                args=[self.course.id]
            )
        )

        self.assertEqual(response.status_code, 200)

        self.assertContains(response, self.course.name)

    def test_nonexistent_course_returns_404(self):

        response = self.client.get(
            reverse(
                "course_detail",
                args=[999999]
            )
        )

        self.assertEqual(response.status_code, 404)