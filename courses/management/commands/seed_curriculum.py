
from collections import defaultdict

from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.db import IntegrityError, transaction

from courses.models import Course, Subject
from courses.curriculum_data import (
    SEMESTER_SUBJECTS,
    curriculum_rows,
)


class Command(BaseCommand):

    help = (
        "Seed illustrative curriculum subjects efficiently "
        "without overwriting existing records."
    )

    def add_arguments(self, parser):

        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Preview curriculum changes without saving them.",
        )

    @transaction.atomic
    def handle(self, *args, **options):

        dry_run = options["dry_run"]

        self.stdout.write(
            "Loading courses and existing curriculum records..."
        )

        # Load and lock courses in a consistent order.

        available_courses = list(
            Course.objects.select_for_update().order_by("pk")
        )

        courses_by_code = defaultdict(list)

        for course in available_courses:

            normalized_code = course.abbreviation.casefold()

            courses_by_code[normalized_code].append(course)

        courses = {}

        # Validate all required courses before inserting records.

        for code, semesters in SEMESTER_SUBJECTS.items():

            matches = courses_by_code.get(
                code.casefold(),
                [],
            )

            if len(matches) != 1:

                raise CommandError(
                    f"Expected exactly one course for {code}."
                )

            course = matches[0]

            if (
                course.duration_years != 4
                or len(semesters) != 8
                or any(len(s) != 3 for s in semesters)
            ):

                raise CommandError(
                    f"Invalid curriculum coverage for {code}."
                )

            courses[code] = course

        # Retrieve all existing subject codes in one query.

        course_ids = [
            course.pk
            for course in courses.values()
        ]

        existing_keys = set(
            Subject.objects.filter(
                course_id__in=course_ids,
            ).values_list(
                "course_id",
                "subject_code",
            )
        )

        subjects_to_create = []

        dataset_keys = set()

        existing = 0

        valid_semesters = {
            "1st Semester",
            "2nd Semester",
        }

        # Prepare and validate the dataset in memory.

        for code, course in courses.items():

            course_created = 0
            course_existing = 0

            rows = list(curriculum_rows(code))

            if len(rows) != 24:

                raise CommandError(
                    f"Expected 24 subjects for {code}."
                )

            for row in rows:

                subject = Subject(
                    course=course,
                    **row,
                )

                key = (
                    course.pk,
                    subject.subject_code,
                )

                if key in dataset_keys:

                    raise CommandError(
                        f"Duplicate dataset subject: "
                        f"{subject.subject_code}."
                    )

                dataset_keys.add(key)

                try:

                    # The course was already retrieved and
                    # validated. Avoid redundant FK queries.
                    #
                    # Uniqueness is checked using dataset_keys
                    # and existing_keys.
                    #
                    # Database constraints remain enforced
                    # when bulk_create executes.

                    subject.full_clean(
                        exclude=["course"],
                        validate_unique=False,
                        validate_constraints=False,
                    )

                    if not subject.subject_name.strip():

                        raise ValidationError(
                            "Subject name cannot be blank."
                        )

                    if not subject.description.strip():

                        raise ValidationError(
                            "Subject description cannot be blank."
                        )

                    if subject.semester not in valid_semesters:

                        raise ValidationError(
                            "Invalid curriculum semester."
                        )

                    if not (
                        1 <= subject.year_level
                        <= course.duration_years
                    ):

                        raise ValidationError(
                            "Invalid curriculum year level."
                        )

                    if subject.units < 1:

                        raise ValidationError(
                            "Subject units must be positive."
                        )

                except ValidationError as exc:

                    raise CommandError(
                        f"Invalid subject "
                        f"{subject.subject_code}: {exc}"
                    ) from exc

                # Preserve existing administrator content.

                if key in existing_keys:

                    existing += 1
                    course_existing += 1

                    continue

                subjects_to_create.append(subject)

                course_created += 1

            self.stdout.write(
                f"{code}: "
                f"{course_created} new, "
                f"{course_existing} existing"
            )

        # Insert validated subjects in batches.

        created = len(subjects_to_create)

        if subjects_to_create:

            self.stdout.write(
                f"Inserting {created} curriculum subjects..."
            )

            try:

                Subject.objects.bulk_create(
                    subjects_to_create,
                    batch_size=100,
                )

            except IntegrityError as exc:

                raise CommandError(
                    "Curriculum insertion failed. "
                    "No curriculum changes were committed."
                ) from exc

        self.stdout.write("")
        self.stdout.write("CURRICULUM SEED SUMMARY")
        self.stdout.write("-" * 40)

        self.stdout.write(
            f"Courses processed: {len(courses)}"
        )

        self.stdout.write(
            f"Subjects created: {created}"
        )

        self.stdout.write(
            f"Subjects existing: {existing}"
        )

        if dry_run:

            transaction.set_rollback(True)

            self.stdout.write(
                self.style.WARNING(
                    "Dry run completed. "
                    "No database changes committed."
                )
            )

        else:

            self.stdout.write(
                self.style.SUCCESS(
                    "Curriculum seeded successfully."
                )
            )
