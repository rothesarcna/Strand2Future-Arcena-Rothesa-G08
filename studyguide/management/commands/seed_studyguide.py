from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from courses.models import (
    Course,
    Career,
    Skill,
    CourseCareer,
    CourseSkill,
)

from courses.skill_data import SKILL_CATEGORIES
from studyguide.models import StudyTopic
from studyguide.seed_data import CONTENT


class Command(BaseCommand):

    help = (
        "Populate Strand2Future study topics, "
        "career associations and skill associations."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Validate and preview changes without saving them.",
        )

    @transaction.atomic
    def handle(self, *args, **options):

        dry_run = options["dry_run"]

        course_map = {}

        # Validate all required courses before changing data.

        for abbreviation in CONTENT:

            matches = Course.objects.filter(
                abbreviation__iexact=abbreviation
            )

            if matches.count() != 1:
                raise CommandError(
                    f"Expected exactly one course for "
                    f"{abbreviation}."
                )

            course_map[abbreviation] = matches.get()

        counters = {
            "courses_processed": 0,
            "topics_created": 0,
            "topics_existing": 0,
            "careers_created": 0,
            "career_links_created": 0,
            "skills_created": 0,
            "skill_links_created": 0,
        }

        for abbreviation, content in CONTENT.items():

            course = course_map[abbreviation]

            self.stdout.write(
                f"Processing {course.name}..."
            )

            # Career information

            for career_title in content["careers"]:

                career, created = Career.objects.get_or_create(
                    title=career_title,
                )

                if created:
                    counters["careers_created"] += 1

                _, linked = CourseCareer.objects.get_or_create(
                    course=course,
                    career=career,
                )

                if linked:
                    counters["career_links_created"] += 1

            # Skill information

            for skill_name in content["skills"]:

                skill, created = Skill.objects.get_or_create(
                    name=skill_name,
                    defaults={"category": SKILL_CATEGORIES[skill_name]},
                )

                if created:
                    counters["skills_created"] += 1

                _, linked = CourseSkill.objects.get_or_create(
                    course=course,
                    skill=skill,
                )

                if linked:
                    counters["skill_links_created"] += 1

            # Study guide topics

            for order, topic_data in enumerate(
                content["topics"],
                start=1,
            ):

                (
                    title,
                    description,
                    objectives,
                    resource_title,
                    resource_url,
                ) = topic_data

                existing_topic = StudyTopic.objects.filter(
                    course=course,
                    title=title,
                ).first()

                if existing_topic:
                    counters["topics_existing"] += 1
                    continue

                topic = StudyTopic(
                    course=course,
                    title=title,
                    description=description,
                    learning_objectives=objectives,
                    resource_title=resource_title,
                    resource_url=resource_url,
                    stage="Before College",
                    year_level=None,
                    order=order,
                )

                topic.full_clean()
                topic.save()

                counters["topics_created"] += 1

            counters["courses_processed"] += 1

        self.stdout.write("")
        self.stdout.write("SEED SUMMARY")
        self.stdout.write("-" * 40)

        for key, value in counters.items():

            label = key.replace("_", " ").title()

            self.stdout.write(
                f"{label}: {value}"
            )

        if dry_run:

            transaction.set_rollback(True)

            self.stdout.write(
                self.style.WARNING(
                    "Dry run completed. No database changes saved."
                )
            )

        else:

            self.stdout.write(
                self.style.SUCCESS(
                    "Educational content seeded successfully."
                )
            )