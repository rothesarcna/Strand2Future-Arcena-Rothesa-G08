from django.db import IntegrityError, transaction
from django.test import TestCase
from courses.models import Course, Subject, Skill
from courses.skill_data import SKILL_CATEGORIES, SKILL_DESCRIPTIONS


class StrictCourseIntegrityTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.course = Course.objects.create(name="IT", abbreviation="BSIT", description="Test", duration_years=4)

    def test_blank_codes(self):
        for code in ("", "   "):
            with self.subTest(code=code), self.assertRaises(IntegrityError), transaction.atomic():
                Course.objects.create(name="Other", abbreviation=code)

    def test_duplicate_codes(self):
        for code in ("BSIT", "bsit", " BSIT "):
            with self.subTest(code=code), self.assertRaises(IntegrityError), transaction.atomic():
                Course.objects.create(name="Other", abbreviation=code)

    def test_invalid_years(self):
        for year in (0, 5):
            with self.subTest(year=year), self.assertRaises(IntegrityError), transaction.atomic():
                Subject.objects.create(course=self.course, subject_code="X", subject_name="Test", year_level=year, semester="1st Semester")

    def test_invalid_semesters(self):
        for semester in ("Summer", "", "Third"):
            with self.subTest(semester=semester), self.assertRaises(IntegrityError), transaction.atomic():
                Subject.objects.create(course=self.course, subject_code="X", subject_name="Test", year_level=1, semester=semester)

    def test_invalid_categories(self):
        for category in ("", "Other"):
            with self.subTest(category=category), self.assertRaises(IntegrityError), transaction.atomic():
                Skill.objects.create(name="Test", category=category)

    def test_valid_values_and_seed_coverage(self):
        self.assertEqual(set(SKILL_CATEGORIES), set(SKILL_DESCRIPTIONS))
        for category in ("Technical", "Soft"):
            Skill.objects.create(name=category, category=category)
        for year in range(1, 5):
            for semester in ("1st Semester", "2nd Semester"):
                Subject.objects.create(course=self.course, subject_code=f"{year}-{semester}", subject_name="Test", year_level=year, semester=semester)
        self.assertEqual(self.course.subjects.count(), 8)
