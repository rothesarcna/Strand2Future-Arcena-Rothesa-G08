from io import StringIO
from django.core.management import call_command, CommandError
from django.test import TestCase
from courses.models import Course
from studyguide.models import StudyTopic
from studyguide.during_college_data import CONTENT
from studyguide.seed_data import CONTENT as BEFORE_CONTENT


class DuringCollegeSeedTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        for code in BEFORE_CONTENT:
            Course.objects.create(name=code, abbreviation=code, duration_years=4, description="Test")

    def seed(self, **kwargs):
        call_command("seed_during_college", stdout=StringIO(), **kwargs)

    def test_coverage(self):
        self.assertEqual(set(CONTENT), set(BEFORE_CONTENT))
        self.seed()
        self.assertEqual(StudyTopic.objects.count(), 120)
        for course in Course.objects.all():
            for year in range(1, 5):
                self.assertEqual(course.study_topics.filter(stage="During College", year_level=year).count(), 2)

    def test_idempotence(self):
        self.seed()
        self.seed()
        self.assertEqual(StudyTopic.objects.count(), 120)

    def test_dry_run(self):
        self.seed(dry_run=True)
        self.assertEqual(StudyTopic.objects.count(), 0)

    def test_preserves_existing_content(self):
        course = Course.objects.get(abbreviation="BSIT")
        row = dict(CONTENT["BSIT"][0], description="Administrator content")
        topic = StudyTopic.objects.create(course=course, **row)
        before = StudyTopic.objects.create(course=course, title="Existing preparation")
        self.seed()
        topic.refresh_from_db()
        self.assertEqual(topic.description, "Administrator content")
        self.assertTrue(StudyTopic.objects.filter(pk=before.pk).exists())
        self.assertEqual(StudyTopic.objects.count(), 121)

    def test_missing_course(self):
        Course.objects.filter(abbreviation="BSIT").delete()
        with self.assertRaises(CommandError):
            self.seed()
        self.assertEqual(StudyTopic.objects.count(), 0)

    def test_conflicting_placement(self):
        course = Course.objects.get(abbreviation="BSIT")
        StudyTopic.objects.create(course=course, title=CONTENT["BSIT"][0]["title"])
        with self.assertRaises(CommandError):
            self.seed()
        self.assertEqual(StudyTopic.objects.count(), 1)
