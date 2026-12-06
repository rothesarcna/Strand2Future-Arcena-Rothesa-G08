from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse

from courses.models import Course

from .models import StudyTopic


User = get_user_model()


class StudyGuideTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.student = User.objects.create_user(
            username="guide_student",
            password="TestPassword123!",
        )

        cls.admin = User.objects.create_user(
            username="guide_admin",
            password="TestPassword123!",
            is_staff=True,
        )

        cls.course = Course.objects.create(
            name="BS Information Technology",
            abbreviation="BSIT",
            duration_years=4,
        )

        cls.other_course = Course.objects.create(
            name="BS Nursing",
            abbreviation="BSN",
            duration_years=4,
        )

        cls.topic = StudyTopic.objects.create(
            course=cls.course,
            title="Programming Fundamentals",
            description="Learn basic programming.",
            learning_objectives="Understand variables.",
            stage="Before College",
            order=1,
        )

        cls.college_topic = StudyTopic.objects.create(
            course=cls.course,
            title="Database Fundamentals",
            stage="During College",
            year_level=1,
            order=2,
        )

    def setUp(self):
        self.client.force_login(self.student)

    def test_guide_list_requires_login(self):
        self.client.logout()

        response = self.client.get(
            reverse("study_guide_list")
        )

        self.assertEqual(response.status_code, 302)

    def test_guide_detail_requires_login(self):
        self.client.logout()

        response = self.client.get(
            reverse(
                "study_guide_detail",
                args=[self.course.pk],
            )
        )

        self.assertEqual(response.status_code, 302)

    def test_student_can_view_guide_list(self):
        response = self.client.get(
            reverse("study_guide_list")
        )

        self.assertEqual(response.status_code, 200)

        self.assertContains(
            response,
            self.course.name,
        )

    def test_student_can_view_guide_detail(self):
        response = self.client.get(
            reverse(
                "study_guide_detail",
                args=[self.course.pk],
            )
        )

        self.assertEqual(response.status_code, 200)

        self.assertContains(
            response,
            self.topic.title,
        )

    def test_guide_search_by_abbreviation(self):
        response = self.client.get(
            reverse("study_guide_list"),
            {"q": "BSIT"},
        )

        self.assertContains(
            response,
            self.course.name,
        )

        self.assertNotContains(
            response,
            self.other_course.name,
        )

    def test_guide_search_no_results(self):
        response = self.client.get(
            reverse("study_guide_list"),
            {"q": "nonexistent-course"},
        )

        self.assertContains(
            response,
            "No courses found",
        )

    def test_guide_topics_are_course_specific(self):
        StudyTopic.objects.create(
            course=self.other_course,
            title="Human Anatomy",
            stage="Before College",
            order=1,
        )

        response = self.client.get(
            reverse(
                "study_guide_detail",
                args=[self.course.pk],
            )
        )

        self.assertNotContains(
            response,
            "Human Anatomy",
        )

    def test_guide_groups_topics_by_stage(self):
        response = self.client.get(
            reverse(
                "study_guide_detail",
                args=[self.course.pk],
            )
        )

        self.assertEqual(
            len(response.context["before_college_topics"]),
            1,
        )

        self.assertEqual(
            len(response.context["during_college_topics"]),
            1,
        )

    def test_empty_guide_displays_message(self):
        response = self.client.get(
            reverse(
                "study_guide_detail",
                args=[self.other_course.pk],
            )
        )

        self.assertContains(
            response,
            "Study Guide Coming Soon",
        )

    def test_invalid_course_returns_404(self):
        response = self.client.get(
            reverse(
                "study_guide_detail",
                args=[999999],
            )
        )

        self.assertEqual(response.status_code, 404)

    def test_admin_cannot_access_student_guide(self):
        self.client.force_login(self.admin)

        response = self.client.get(
            reverse("study_guide_list")
        )

        self.assertEqual(response.status_code, 403)

    def test_guide_rejects_post_requests(self):
        response = self.client.post(
            reverse("study_guide_list")
        )

        self.assertEqual(response.status_code, 405)

    def test_duplicate_topic_rejected(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                StudyTopic.objects.create(
                    course=self.course,
                    title=self.topic.title,
                    stage="Before College",
                    order=3,
                )

    def test_zero_order_rejected(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                StudyTopic.objects.create(
                    course=self.course,
                    title="Invalid Order",
                    stage="Before College",
                    order=0,
                )

    def test_before_college_cannot_have_year_level(self):
        topic = StudyTopic(
            course=self.course,
            title="Invalid Preparation Stage",
            stage="Before College",
            year_level=1,
        )

        with self.assertRaises(ValidationError):
            topic.full_clean()

    def test_during_college_requires_year_level(self):
        topic = StudyTopic(
            course=self.course,
            title="Missing Year Level",
            stage="During College",
        )

        with self.assertRaises(ValidationError):
            topic.full_clean()

    def test_year_level_cannot_exceed_duration(self):
        topic = StudyTopic(
            course=self.course,
            title="Invalid Year Level",
            stage="During College",
            year_level=5,
        )

        with self.assertRaises(ValidationError):
            topic.full_clean()

    def test_resource_url_requires_title(self):
        topic = StudyTopic(
            course=self.course,
            title="Resource Validation",
            stage="Before College",
            resource_url="https://example.com/",
        )

        with self.assertRaises(ValidationError):
            topic.full_clean()

    def test_valid_study_topic(self):
        topic = StudyTopic(
            course=self.course,
            title="Computer Systems",
            stage="Before College",
            order=3,
            resource_title="Learning Resource",
            resource_url="https://example.com/",
        )

        topic.full_clean()

        topic.save()

        self.assertIsNotNone(topic.pk)