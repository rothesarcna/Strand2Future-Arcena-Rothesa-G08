from collections import defaultdict
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction, IntegrityError
from courses.models import Course
from studyguide.models import StudyTopic
from studyguide.during_college_data import CONTENT


class Command(BaseCommand):
    help = "Seed during-college study topics without overwriting existing content."

    def add_arguments(self, parser):
        parser.add_argument("--dry-run", action="store_true")

    @transaction.atomic
    def handle(self, *args, **options):
        by_code = defaultdict(list)
        for course in Course.objects.select_for_update().order_by("pk"):
            by_code[course.abbreviation.casefold()].append(course)
        courses = {}
        for code, rows in CONTENT.items():
            matches = by_code[code.casefold()]
            if len(matches) != 1 or matches[0].duration_years != 4:
                raise CommandError(f"Expected one four-year course for {code}.")
            if len(rows) != 8 or any(sum(r["year_level"] == y for r in rows) != 2 for y in range(1, 5)):
                raise CommandError(f"Invalid year coverage for {code}.")
            courses[code] = matches[0]
        existing = {(c, t): (s, y) for c, t, s, y in StudyTopic.objects.filter(
            course_id__in=[c.pk for c in courses.values()]
        ).values_list("course_id", "title", "stage", "year_level")}
        pending, seen = [], set()
        skipped = 0
        for code, course in courses.items():
            for row in CONTENT[code]:
                topic = StudyTopic(course=course, **row)
                key = (course.pk, topic.title)
                if key in seen:
                    raise CommandError(f"Duplicate topic: {topic.title}")
                seen.add(key)
                try:
                    topic.full_clean(exclude=["course"], validate_unique=False, validate_constraints=False)
                    if topic.stage != "During College" or not 1 <= topic.year_level <= 4 or topic.order < 1:
                        raise ValidationError("Invalid stage, year or order.")
                    if not all(v.strip() for v in (topic.description, topic.learning_objectives, topic.resource_title)) or not topic.resource_url.startswith("https://"):
                        raise ValidationError("Incomplete study content.")
                except ValidationError as exc:
                    raise CommandError(f"Invalid topic {topic.title}: {exc}") from exc
                if key in existing:
                    if existing[key] != (topic.stage, topic.year_level):
                        raise CommandError(f"Existing topic has conflicting placement: {topic.title}")
                    skipped += 1
                else:
                    pending.append(topic)
            self.stdout.write(f"{code}: validated 8 topics")
        try:
            StudyTopic.objects.bulk_create(pending, batch_size=100)
        except IntegrityError as exc:
            raise CommandError("Insertion failed; transaction rolled back.") from exc
        self.stdout.write(f"Courses processed: {len(courses)}")
        self.stdout.write(f"Topics created: {len(pending)}")
        self.stdout.write(f"Topics existing: {skipped}")
        if options["dry_run"]:
            transaction.set_rollback(True)
            self.stdout.write("Dry run completed. No database changes committed.")
        else:
            self.stdout.write(self.style.SUCCESS("During-college topics seeded successfully."))
