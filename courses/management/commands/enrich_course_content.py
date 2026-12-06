
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from courses.models import Career, Skill
from courses.career_data import CAREER_DESCRIPTIONS
from courses.skill_data import SKILL_DESCRIPTIONS


class Command(BaseCommand):
    help = (
        "Populate missing career and skill descriptions "
        "without overwriting existing educational content."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Preview changes without saving them.",
        )

    def validate_content(self, model, field, descriptions):
        invalid = [
            name
            for name, description in descriptions.items()
            if not isinstance(description, str)
            or not description.strip()
        ]

        if invalid:
            raise CommandError(
                f"Invalid {model.__name__} descriptions: "
                f"{', '.join(sorted(invalid))}"
            )

        existing = set(
            model.objects.values_list(field, flat=True)
        )

        expected = set(descriptions)

        missing_records = expected - existing
        missing_descriptions = existing - expected

        if missing_records:
            raise CommandError(
                f"Missing {model.__name__} database records: "
                f"{', '.join(sorted(missing_records))}"
            )

        if missing_descriptions:
            raise CommandError(
                f"Missing {model.__name__} description mappings: "
                f"{', '.join(sorted(missing_descriptions))}"
            )

    def enrich_records(self, model, field, descriptions):
        updated = 0
        preserved = 0

        records = model.objects.select_for_update().order_by(field)

        for record in records:
            name = getattr(record, field)

            if name not in descriptions:
                raise CommandError(
                    f"No description mapping for {name}."
                )

            if record.description.strip():
                preserved += 1
                continue

            record.description = descriptions[name].strip()

            record.full_clean()
            record.save(update_fields=["description"])

            updated += 1

        return updated, preserved

    @transaction.atomic
    def handle(self, *args, **options):
        dry_run = options["dry_run"]

        self.stdout.write(
            self.style.MIGRATE_HEADING(
                "\nStrand2Future Educational Content Enrichment"
            )
        )

        if dry_run:
            self.stdout.write(
                self.style.WARNING(
                    "DRY RUN: Changes will not be committed."
                )
            )

        self.validate_content(
            Career,
            "title",
            CAREER_DESCRIPTIONS,
        )

        self.validate_content(
            Skill,
            "name",
            SKILL_DESCRIPTIONS,
        )

        career_updated, career_preserved = self.enrich_records(
            Career,
            "title",
            CAREER_DESCRIPTIONS,
        )

        skill_updated, skill_preserved = self.enrich_records(
            Skill,
            "name",
            SKILL_DESCRIPTIONS,
        )

        self.stdout.write("\nCAREER CONTENT")
        self.stdout.write(
            f"Total careers: {Career.objects.count()}"
        )
        self.stdout.write(
            f"Descriptions updated: {career_updated}"
        )
        self.stdout.write(
            f"Existing descriptions preserved: {career_preserved}"
        )

        self.stdout.write("\nSKILL CONTENT")
        self.stdout.write(
            f"Total skills: {Skill.objects.count()}"
        )
        self.stdout.write(
            f"Descriptions updated: {skill_updated}"
        )
        self.stdout.write(
            f"Existing descriptions preserved: {skill_preserved}"
        )

        self.stdout.write("\nSUMMARY")
        self.stdout.write(
            f"Total descriptions updated: "
            f"{career_updated + skill_updated}"
        )
        self.stdout.write(
            f"Total descriptions preserved: "
            f"{career_preserved + skill_preserved}"
        )

        if dry_run:
            transaction.set_rollback(True)

            self.stdout.write(
                self.style.WARNING(
                    "\nDry run completed. "
                    "No database changes committed."
                )
            )
        else:
            self.stdout.write(
                self.style.SUCCESS(
                    "\nEducational content enrichment "
                    "completed successfully."
                )
            )
