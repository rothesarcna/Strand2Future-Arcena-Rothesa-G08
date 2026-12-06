
from io import StringIO

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase

from courses.models import Career, Skill
from courses.career_data import CAREER_DESCRIPTIONS
from courses.skill_data import SKILL_DESCRIPTIONS, SKILL_CATEGORIES
from studyguide.seed_data import CONTENT


class EducationalContentDataTests(TestCase):

    def test_career_description_count(self):
        self.assertEqual(len(CAREER_DESCRIPTIONS), 71)

    def test_skill_description_count(self):
        self.assertEqual(len(SKILL_DESCRIPTIONS), 58)

    def test_all_careers_have_descriptions(self):
        for title, description in CAREER_DESCRIPTIONS.items():
            with self.subTest(career=title):
                self.assertIsInstance(description, str)
                self.assertTrue(description.strip())

    def test_all_skills_have_descriptions(self):
        for name, description in SKILL_DESCRIPTIONS.items():
            with self.subTest(skill=name):
                self.assertIsInstance(description, str)
                self.assertTrue(description.strip())

    def test_career_dataset_coverage(self):
        expected = {
            career
            for course in CONTENT.values()
            for career in course["careers"]
        }

        self.assertEqual(
            expected,
            set(CAREER_DESCRIPTIONS),
        )

    def test_skill_dataset_coverage(self):
        expected = {
            skill
            for course in CONTENT.values()
            for skill in course["skills"]
        }

        self.assertEqual(
            expected,
            set(SKILL_DESCRIPTIONS),
        )


class EnrichCourseContentCommandTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        Career.objects.bulk_create([
            Career(title=title, description="")
            for title in CAREER_DESCRIPTIONS
        ])

        Skill.objects.bulk_create([
            Skill(name=name, description="", category=SKILL_CATEGORIES[name])
            for name in SKILL_DESCRIPTIONS
        ])

    def run_command(self, **options):
        output = StringIO()

        call_command(
            "enrich_course_content",
            stdout=output,
            **options,
        )

        return output.getvalue()

    def test_populates_all_career_descriptions(self):
        self.run_command()

        for career in Career.objects.all():
            self.assertEqual(
                career.description,
                CAREER_DESCRIPTIONS[career.title].strip(),
            )

    def test_populates_all_skill_descriptions(self):
        self.run_command()

        for skill in Skill.objects.all():
            self.assertEqual(
                skill.description,
                SKILL_DESCRIPTIONS[skill.name].strip(),
            )

    def test_preserves_existing_career_description(self):
        career = Career.objects.first()
        career.description = "Administrator-written career content."
        career.save(update_fields=["description"])

        self.run_command()

        career.refresh_from_db()

        self.assertEqual(
            career.description,
            "Administrator-written career content.",
        )

    def test_preserves_existing_skill_description(self):
        skill = Skill.objects.first()
        skill.description = "Administrator-written skill content."
        skill.save(update_fields=["description"])

        self.run_command()

        skill.refresh_from_db()

        self.assertEqual(
            skill.description,
            "Administrator-written skill content.",
        )

    def test_dry_run_does_not_save_changes(self):
        output = self.run_command(dry_run=True)

        self.assertEqual(
            Career.objects.filter(description="").count(),
            71,
        )

        self.assertEqual(
            Skill.objects.filter(description="").count(),
            58,
        )

        self.assertIn(
            "No database changes committed",
            output,
        )

    def test_repeated_execution_is_idempotent(self):
        self.run_command()

        careers_before = list(
            Career.objects.order_by("pk").values()
        )

        skills_before = list(
            Skill.objects.order_by("pk").values()
        )

        output = self.run_command()

        self.assertEqual(
            careers_before,
            list(Career.objects.order_by("pk").values()),
        )

        self.assertEqual(
            skills_before,
            list(Skill.objects.order_by("pk").values()),
        )

        self.assertIn(
            "Total descriptions updated: 0",
            output,
        )

    def test_does_not_create_duplicate_records(self):
        self.run_command()
        self.run_command()

        self.assertEqual(Career.objects.count(), 71)
        self.assertEqual(Skill.objects.count(), 58)

    def test_missing_career_record_prevents_update(self):
        Career.objects.first().delete()

        with self.assertRaises(CommandError):
            self.run_command()

        self.assertEqual(
            Career.objects.filter(description="").count(),
            70,
        )

        self.assertEqual(
            Skill.objects.filter(description="").count(),
            58,
        )

    def test_missing_skill_record_prevents_update(self):
        Skill.objects.first().delete()

        with self.assertRaises(CommandError):
            self.run_command()

        self.assertEqual(
            Career.objects.filter(description="").count(),
            71,
        )

        self.assertEqual(
            Skill.objects.filter(description="").count(),
            57,
        )

    def test_unmapped_career_prevents_update(self):
        Career.objects.create(
            title="Unmapped Test Career",
            description="",
        )

        with self.assertRaises(CommandError):
            self.run_command()

        self.assertEqual(
            Career.objects.filter(description="").count(),
            72,
        )

        self.assertEqual(
            Skill.objects.filter(description="").count(),
            58,
        )

    def test_unmapped_skill_prevents_update(self):
        Skill.objects.create(
            name="Unmapped Test Skill",
            category="Technical",
            description="",
        )

        with self.assertRaises(CommandError):
            self.run_command()

        self.assertEqual(
            Career.objects.filter(description="").count(),
            71,
        )

        self.assertEqual(
            Skill.objects.filter(description="").count(),
            59,
        )

    def test_whitespace_only_description_is_updated(self):
        career = Career.objects.first()
        career.description = "   "
        career.save(update_fields=["description"])

        skill = Skill.objects.first()
        skill.description = "   "
        skill.save(update_fields=["description"])

        self.run_command()

        career.refresh_from_db()
        skill.refresh_from_db()

        self.assertEqual(
            career.description,
            CAREER_DESCRIPTIONS[career.title].strip(),
        )

        self.assertEqual(
            skill.description,
            SKILL_DESCRIPTIONS[skill.name].strip(),
        )
