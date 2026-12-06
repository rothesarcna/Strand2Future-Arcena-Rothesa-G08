from io import StringIO

from django.core.management import call_command, CommandError
from django.test import TestCase

from courses.models import (
    Course,
    Career,
    Skill,
    CourseCareer,
    CourseSkill,
)

from studyguide.models import StudyTopic
from studyguide.seed_data import CONTENT


class StudyGuideSeedTests(TestCase):

    @classmethod
    def setUpTestData(cls):

        for abbreviation in CONTENT:

            Course.objects.create(
                name=f"Test Course {abbreviation}",
                abbreviation=abbreviation,
                duration_years=4,
                description="Test degree program.",
            )

    def run_seed(self, **kwargs):

        call_command(
            "seed_studyguide",
            stdout=StringIO(),
            **kwargs,
        )

    def test_seed_creates_45_topics(self):

        self.run_seed()

        self.assertEqual(
            StudyTopic.objects.count(),
            45,
        )

    def test_seed_creates_75_career_associations(self):

        self.run_seed()

        self.assertEqual(
            CourseCareer.objects.count(),
            75,
        )

    def test_seed_creates_75_skill_associations(self):

        self.run_seed()

        self.assertEqual(
            CourseSkill.objects.count(),
            75,
        )

    def test_every_course_has_complete_content(self):

        self.run_seed()

        for course in Course.objects.all():

            with self.subTest(course=course.abbreviation):

                self.assertEqual(
                    course.study_topics.count(),
                    3,
                )

                self.assertEqual(
                    course.careers.count(),
                    5,
                )

                self.assertEqual(
                    course.skills.count(),
                    5,
                )

    def test_seed_is_idempotent(self):

        self.run_seed()
        self.run_seed()

        self.assertEqual(
            StudyTopic.objects.count(),
            45,
        )

        self.assertEqual(
            CourseCareer.objects.count(),
            75,
        )

        self.assertEqual(
            CourseSkill.objects.count(),
            75,
        )

    def test_dry_run_does_not_save_records(self):

        self.run_seed(dry_run=True)

        self.assertEqual(
            StudyTopic.objects.count(),
            0,
        )

        self.assertEqual(
            Career.objects.count(),
            0,
        )

        self.assertEqual(
            Skill.objects.count(),
            0,
        )

        self.assertEqual(
            CourseCareer.objects.count(),
            0,
        )

        self.assertEqual(
            CourseSkill.objects.count(),
            0,
        )

    def test_seed_preserves_existing_topic_content(self):

        course = Course.objects.get(
            abbreviation="BSIT",
        )

        topic = StudyTopic.objects.create(
            course=course,
            title="Programming Fundamentals",
            description="Administrator-edited description.",
            stage="Before College",
            order=1,
        )

        self.run_seed()

        topic.refresh_from_db()

        self.assertEqual(
            topic.description,
            "Administrator-edited description.",
        )

    def test_missing_course_prevents_partial_seed(self):

        Course.objects.filter(
            abbreviation="BSIT"
        ).delete()

        with self.assertRaises(CommandError):

            self.run_seed()

        self.assertEqual(
            StudyTopic.objects.count(),
            0,
        )

        self.assertEqual(
            CourseCareer.objects.count(),
            0,
        )

        self.assertEqual(
            CourseSkill.objects.count(),
            0,
        )

    def test_seed_topics_have_learning_resources(self):

        self.run_seed()

        for topic in StudyTopic.objects.all():

            with self.subTest(topic=topic.title):

                self.assertTrue(
                    topic.description.strip()
                )

                self.assertTrue(
                    topic.learning_objectives.strip()
                )

                self.assertTrue(
                    topic.resource_title.strip()
                )

                self.assertTrue(
                    topic.resource_url.startswith(
                        "https://"
                    )
                )