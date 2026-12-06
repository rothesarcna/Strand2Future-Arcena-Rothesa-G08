from collections import Counter
from io import StringIO
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase
from courses.models import Course, Subject
from courses.curriculum_data import SEMESTER_SUBJECTS, curriculum_rows
from studyguide.seed_data import CONTENT


class CurriculumTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        for code in CONTENT:
            Course.objects.create(name=code, abbreviation=code, duration_years=4, description="Test course")

    def seed(self, **kwargs):
        call_command("seed_curriculum", stdout=StringIO(), **kwargs)

    def test_dataset_coverage(self):
        self.assertEqual(set(SEMESTER_SUBJECTS), set(CONTENT))
        for code in CONTENT:
            rows = list(curriculum_rows(code))
            self.assertEqual(len(rows), 24)
            self.assertEqual(len({r["subject_code"] for r in rows}), 24)
            self.assertEqual(Counter((r["year_level"], r["semester"]) for r in rows), Counter({(y, s): 3 for y in range(1, 5) for s in ("1st Semester", "2nd Semester")}))

    def test_seed(self):
        self.seed()
        self.assertEqual(Subject.objects.count(), 360)
        for course in Course.objects.all():
            self.assertEqual(course.subjects.count(), 24)

    def test_dry_run(self):
        self.seed(dry_run=True)
        self.assertEqual(Subject.objects.count(), 0)

    def test_idempotence_and_preservation(self):
        self.seed()
        subject = Subject.objects.first()
        subject.description = "Administrator content"
        subject.save()
        self.seed()
        subject.refresh_from_db()
        self.assertEqual(subject.description, "Administrator content")
        self.assertEqual(Subject.objects.count(), 360)

    def test_missing_course(self):
        Course.objects.filter(abbreviation="BSIT").delete()
        with self.assertRaises(CommandError):
            self.seed()
        self.assertEqual(Subject.objects.count(), 0)

    def test_wrong_duration(self):
        Course.objects.filter(abbreviation="BSIT").update(duration_years=3)
        with self.assertRaises(CommandError):
            self.seed()
        self.assertEqual(Subject.objects.count(), 0)
