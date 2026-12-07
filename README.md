# Strand2Future

**Choose Your Course. Plan Your Future.**

A web-based college guidance system for Grade 11 and Grade 12 students, developed by Rothesa V. Arcena, CSIT327-G08, Cebu Institute of Technology – University.

- Live URL: https://strand2future.onrender.com/
- Repository: https://github.com/rothesarcna/Strand2Future-Arcena-Rothesa-G08
- PD4 release: December 2026.

## Features

- Student registration, username/password authentication, profile management, password visibility and password-confirmed account deletion.
- Multiple-choice assessment with stable per-attempt answer randomization, saved drafts, resumption and history.
- Three ranked course recommendations using predefined weighted scoring rules.
- Searchable course catalog, representative curriculum, careers and technical/soft skills.
- Advance Study Guide with before-college and year-based during-college topics, objectives and external resources.
- Saved courses and historical recommendations.
- Staff dashboard and permission-controlled Django administration, including course activation/deactivation.
- Responsive interface, animated landing page, 15 course-specific illustrations, light/dark/system appearance and custom error pages.

## Technology

Python, Django, HTML, CSS, JavaScript, PostgreSQL (Supabase), Render, Gunicorn, WhiteNoise, psycopg and GitHub. Dependency versions are pinned in `requirements.txt`.

## Local setup (Windows PowerShell)

```powershell
git clone https://github.com/rothesarcna/Strand2Future-Arcena-Rothesa-G08.git
cd Strand2Future-Arcena-Rothesa-G08
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Create an untracked `.env` with `DEBUG=True`, a local secret key, and the appropriate database settings. Use a PostgreSQL `DATABASE_URL` for hosted database access; debug mode without database configuration uses local SQLite. Never commit actual credentials.

```powershell
python manage.py migrate
python manage.py check
python manage.py runserver
```

The catalog and scoring configuration require preloaded data. The existing hosted database contains this data; a fresh database is not automatically populated by migrations. The following commands enrich existing course records, rather than creating the entire initial assessment dataset:

```powershell
python manage.py seed_studyguide --dry-run
python manage.py enrich_course_content --dry-run
python manage.py seed_curriculum --dry-run
python manage.py seed_during_college --dry-run
```

Review dry-run results before removing `--dry-run`. Do not overwrite or modify shared production content without authorization.

## Production deployment

Use Render with the `main` branch and hosted Supabase PostgreSQL. Configure `DEBUG=False`, `SECRET_KEY`, `DATABASE_URL`, `ALLOWED_HOSTS=strand2future.onrender.com`, and `CSRF_TRUSTED_ORIGINS=https://strand2future.onrender.com` as environment variables. PostgreSQL connections require SSL.

- Build: `bash build.sh` (installs dependencies, collects static assets and applies migrations).
- Recommended start command: `gunicorn config.wsgi:application` (verify actual Render configuration).
- Verify the deployed commit, HTTPS, static assets, database connectivity and student/staff workflows after release.

## Demonstration accounts

The following dedicated test accounts are provided for system evaluation.

| Role | Username | Password |
| --- | --- | --- |
| Student | `pd2_student` | `S2FStudent@2026` |
| Administrator | `pd2_admin` | `S2FAdmin@2026` |

Login URL: https://strand2future.onrender.com/

The student account provides access to the career assessment, course recommendations, course catalog, Advance Study Guide, saved courses and assessment history.

The administrator account provides access to the administrator dashboard and authorized content management functions.

These accounts are intended for demonstration and academic evaluation only.

## Testing

```powershell
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py migrate --plan
python manage.py test
```

Latest local test output (December 7, 2026): 232 tests passed in 7.046 seconds, including 7 account deletion and 6 option randomization tests; no system check issues, no pending migrations in earlier checks. Automated tests use isolated in-memory SQLite. PostgreSQL migration checks were performed separately. Production settings simulation retained mail.E001 and security.W005/W021 exceptions (email disabled; HSTS subdomain and preload disabled). Latest live release verification remains pending.

## Content and limitations

Reported inventory: 15 courses, 360 representative subjects, 71 careers, 58 skills, 45 before-college and 120 during-college topics, 10 questions, 50 options and 150 scoring rules. Curricula are illustrative; recommendations are not professionally validated psychometric advice. External resources are not hosted by the application. Email-based password recovery is not implemented. Full historical configuration versioning, PostgreSQL automated integration testing and formal production load testing remain future work.

## Documentation

- `docs/Strand2Future-Arcena-Rothesa-G08-PD2.pdf`
- `docs/Strand2Future-Arcena-Rothesa-G08-PD3.pdf`
- `docs/Strand2Future-Arcena-Rothesa-G08-SDD.pdf`

Development workflow: feature/fix/documentation branches → pull request to `develop` → verified release pull request to `main`.
