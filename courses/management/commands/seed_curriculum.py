from django.core.management.base import BaseCommand, CommandError
from django.core.exceptions import ValidationError
from django.db import transaction
from courses.models import Course, Subject
from courses.curriculum_data import SEMESTER_SUBJECTS, curriculum_rows


class Command(BaseCommand):
    help = "Seed illustrative curriculum subjects without overwriting existing records."

    def add_arguments(self, parser):
        parser.add_argument("--dry-run", action="store_true")

    @transaction.atomic
    def handle(self, *args, **options):
        courses = {}
        for code, semesters in SEMESTER_SUBJECTS.items():
            matches = Course.objects.select_for_update().filter(abbreviation__iexact=code)
            if matches.count() != 1:
                raise CommandError(f"Expected exactly one course for {code}.")
            course = matches.get()
            if course.duration_years != 4 or len(semesters) != 8 or any(len(s) != 3 for s in semesters):
                raise CommandError(f"Invalid curriculum coverage for {code}.")
            courses[code] = course
        created = existing = 0
        for code, course in courses.items():
            for row in curriculum_rows(code):
                if Subject.objects.filter(course=course, subject_code=row["subject_code"]).exists():
                    existing += 1
                    continue
                subject = Subject(course=course, **row)
                try:
                    subject.full_clean()
                except ValidationError as exc:
                    raise CommandError(f"Invalid subject {row['subject_code']}: {exc}") from exc
                subject.save()
                created += 1
        self.stdout.write(f"Courses processed: {len(courses)}")
        self.stdout.write(f"Subjects created: {created}")
        self.stdout.write(f"Subjects existing: {existing}")
        if options["dry_run"]:
            transaction.set_rollback(True)
            self.stdout.write("Dry run completed. No database changes committed.")
        else:
            self.stdout.write(self.style.SUCCESS("Curriculum seeded successfully."))
