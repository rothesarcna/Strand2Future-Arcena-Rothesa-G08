# Strand2Future

### Choose Your Course. Plan Your Future.

Strand2Future is a web-based course guidance system designed to help Grade 11 and Grade 12 students explore possible college courses based on their interests, skills, and preferences.

The system provides a centralized platform for career assessments, personalized course recommendations, course exploration, career opportunities, and academic planning.

## Live Application

**Website:** https://strand2future.onrender.com/

**GitHub Repository:** https://github.com/rothesarcna/Strand2Future-Arcena-Rothesa-G08

> The application is hosted on Render and uses Supabase PostgreSQL for persistent database storage. The initial loading time may be longer when the hosting service is inactive.

## Project Overview

Choosing a college course can be difficult, especially for students who are still unsure about their interests and future career paths.

Strand2Future helps students make more informed academic decisions through an interest and skills assessment, weighted course recommendations, detailed course information, career opportunities, and relevant skills.

Students can complete assessments, save unfinished responses, review previous recommendations, and bookmark courses that match their interests.

Project Development 3 focuses on strengthening the reliability, security, validation, database integrity, and maintainability of the existing system without introducing new user-facing features.

## Project Information

| Information | Details |
|---|---|
| System Name | Strand2Future |
| Developer | Rothesa V. Arcena |
| Section | G08 |
| Institution | Cebu Institute of Technology - University |
| Development Phase | PD3 - System Hardening and Testing |
| Deployment Platform | Render |
| Database Provider | Supabase |
| Database Management System | PostgreSQL |
| Automated Testing | Django Test Framework |
| Total Automated Tests | 125 |
| Test Success Rate | 100% |

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming language |
| Django | Web application framework |
| HTML | Page structure |
| CSS | Styling and responsive layouts |
| JavaScript | Client-side interactions |
| PostgreSQL | Relational database |
| Supabase | Cloud database hosting |
| Render | Web application deployment |
| Gunicorn | Production WSGI server |
| WhiteNoise | Production static file management |
| Django Environ | Environment configuration |
| Git and GitHub | Version control and development workflow |
| SQLite | Isolated automated testing database |
| Django Test Framework | Automated system testing |
| Plus Jakarta Sans | Application typography |
| Visual Studio Code | Development environment |

## Main Features

### 1. User Account Management

- Student account registration
- User authentication
- Secure password hashing
- Login and logout
- Student profile viewing and editing
- Role-based access control
- Separate student and administrator dashboards
- Protected routes and authorized record access
- Server-side registration validation
- Server-side profile validation
- Restricted HTTP request methods
- Clear success and error messages

### 2. Career Assessment

- Database-driven assessment questions
- Multiple-choice answer options
- Interest and skills assessment
- Live assessment progress indicator
- Save unfinished assessment responses
- Resume existing assessment attempts
- Final assessment submission
- Required-answer validation
- Assessment configuration consistency checks
- Detection of outdated signed assessment drafts
- Prevention of duplicate unfinished assessments through the normal start workflow
- Protection against duplicate submissions
- Protection against unauthorized assessment access

### 3. Personalized Course Recommendations

- Weighted course recommendation algorithm
- Database-driven course scoring rules
- Automatic score calculation
- Three highest-ranked course recommendations
- Recommendation scores and explanations
- Consistent ranking and tie-breaking rules
- Direct access to recommended course details
- Persistent recommendation records
- Positive recommendation rank validation
- Unique recommendation ranks per assessment
- Duplicate recommendation prevention
- Atomic recommendation generation
- Career guidance disclaimer

### 4. Assessment History

- View previous assessment attempts
- Identify completed and unfinished assessments
- Resume unfinished assessments
- Review previously generated recommendations
- Delete assessment records with confirmation
- Student-specific assessment history
- Protection against unauthorized record modification
- Protection against unauthorized record deletion
- Preservation of referenced questions and answer options

### 5. Course Catalog

- Browse 15 college courses
- Search available courses
- View course descriptions
- View course duration
- Explore curriculum and subject information
- Discover related career opportunities
- Explore relevant skills
- Optimized retrieval of related course information

### 6. Saved Courses

- Bookmark courses from the course catalog
- Bookmark recommended courses
- View personal saved course collections
- Remove saved courses
- Prevent duplicate bookmarks
- Restrict saved course access to the account owner
- POST-only bookmark creation and removal
- Clear bookmark operation feedback

### 7. Student Dashboard

- Personalized dashboard
- Available course statistics
- Completed assessment statistics
- Saved course statistics
- Resume unfinished assessments
- Access recent recommendations
- Access recently saved courses
- Quick navigation to system features
- Student-specific information retrieval

### 8. Administrator Management

- Administrator authentication
- Database-driven administrator dashboard
- Registered user management
- Course information management
- Assessment question management
- Answer option management
- Weighted scoring rule management
- Assessment record monitoring
- Recommendation record monitoring
- Saved course record monitoring
- Django Administration integration
- Server-side administrator access restrictions
- Optimized dashboard statistics

### 9. System Error Handling

- Custom 403 Access Denied page
- Custom 404 Page Not Found page
- Custom 500 Internal Server Error page
- Consistent Strand2Future branding
- User-friendly error descriptions
- Navigation back to the home page
- Protection against exposure of internal debugging information when DEBUG is disabled
- Automated error page verification

## Core Feature

### Career Assessment and Personalized Course Recommendation

The core feature implemented during Project Development 2 and hardened during Project Development 3 is the Career Assessment and Personalized Course Recommendation module.

This module provides a complete vertical slice connecting the user interface, Django forms, views, business logic, database models, and PostgreSQL database.

### User Flow

1. The student registers or logs into an existing account.
2. The student accesses the personalized dashboard.
3. The student starts a career assessment.
4. The system checks the availability of assessment questions and answer options.
5. The system creates or retrieves an unfinished assessment attempt.
6. The student answers the assessment questions.
7. The student may save unfinished responses and resume later.
8. The system checks whether the assessment configuration has changed.
9. The student submits the completed assessment.
10. The system validates all required answers.
11. The recommendation engine calculates weighted course scores.
12. The system ranks and stores the three highest-ranked eligible courses.
13. The assessment attempt is marked as completed.
14. The student views personalized course recommendations.
15. The student explores or bookmarks recommended courses.
16. The student can review or delete previous assessment attempts.

## CRUD Operations

| Operation | Implementation |
|---|---|
| Create | Start a new assessment attempt and create answer records. |
| Read | View assessment questions, saved responses, recommendations, and assessment history. |
| Update | Modify and save answers in an unfinished assessment. |
| Delete | Delete an owned assessment attempt through a confirmation page and POST request. |

Completed assessment answers cannot be modified through the student assessment workflow to preserve the consistency of generated recommendations.

## Recommendation Algorithm

Strand2Future uses a rule-based weighted scoring algorithm to generate personalized course recommendations.

The algorithm performs the following operations:

1. Retrieves the student's selected assessment answers.
2. Validates that all required assessment questions have been answered.
3. Validates that selected options belong to their corresponding questions.
4. Checks assessment configuration consistency.
5. Retrieves the course scoring rules associated with each answer.
6. Calculates the accumulated weighted score for each eligible course.
7. Ranks courses according to their total scores.
8. Resolves tied scores using consistent tie-breaking rules.
9. Verifies that at least three eligible courses are available.
10. Selects the three highest-ranked eligible courses.
11. Generates recommendation explanations.
12. Stores the recommendations in the database.
13. Marks the assessment attempt as completed.

Recommendation generation and assessment completion are performed within database transactions to prevent partially saved results.

The recommendation engine is implemented in:

`recommendations/services.py`

### Recommendation Disclaimer

The recommendations generated by Strand2Future are intended to support academic exploration and decision-making.

The system uses predefined weighted scoring rules that have not yet undergone professional psychometric validation.

Recommendations should not be considered a substitute for professional career guidance, academic counseling, or individual career assessment.

## Assessment Configuration Consistency

PD3 introduces assessment configuration signatures to reduce inconsistencies caused by changes to assessment questions, answer options, and scoring rules.

The configuration signature is generated using SHA-256 hashing.

The signature represents the active assessment configuration, including:

- Active assessment questions
- Question text
- Question categories
- Question ordering
- Available answer options
- Course scoring rules
- Configured scoring weights

When a new assessment attempt is created, its configuration signature is stored in the database.

Before saving or submitting a signed assessment attempt, the system compares the stored signature with the current assessment configuration.

If the configuration has changed, the affected draft is blocked from continuing under the outdated configuration. The student receives an appropriate message and may delete the outdated attempt and start a new assessment.

The configuration signature implementation is located in:

`assessments/configuration.py`

### Configuration Limitations

Assessment configuration signatures provide change detection but do not implement complete historical configuration versioning.

Legacy unsigned assessment drafts cannot recover their original assessment configuration and may adopt the current configuration when processed.

Concurrent administrator changes are checked during assessment processing, but full configuration versioning and stronger coordination of concurrent configuration updates remain future improvements.

## Validation and Business Rules

### Account Validation

- Registration information must satisfy server-side form validation.
- Authentication requires valid credentials.
- Inactive accounts are not permitted to access protected student or administrator functionality.
- Student profile updates must satisfy server-side validation.
- Account and profile updates are performed within appropriate database transactions.
- Logout requires an authenticated POST request.

### Assessment Validation

- Only authenticated students can take career assessments.
- Active assessment questions must be available before starting an assessment.
- Each active question must have sufficient answer options before a new assessment is started.
- All active assessment questions must be answered before final submission.
- Unfinished assessment responses may be saved.
- Selected answers must belong to their corresponding questions.
- Each question can have only one selected answer per assessment attempt.
- Unsupported assessment actions are rejected.
- Students can only access and manage their own assessment records.
- Completed assessments cannot be modified through the student assessment workflow.
- Signed assessment drafts are checked for configuration changes.
- Duplicate submission requests do not regenerate completed recommendations.

### Recommendation Validation

- Course recommendations follow configured weighted scoring rules.
- At least three eligible courses must be available before assessment completion.
- Only the three highest-ranked eligible courses are recommended.
- Recommendation ranks must be positive.
- Recommendation ranks must be unique within an assessment attempt.
- Duplicate course recommendations are prevented.
- Recommendation generation and assessment completion use database transactions.

### Record Management

- Duplicate saved courses are prevented.
- Students can only access their own saved course records.
- Assessment deletion requires confirmation.
- Assessment deletion requires a POST request.
- Bookmark creation and removal require POST requests.
- Invalid or unauthorized record identifiers return appropriate error responses.
- Referenced assessment questions and answer options are protected from deletion.
- Data-changing operations use CSRF protection.

### Model-Level Validation

Model-level validation checks include:

- A completed assessment must have a completion timestamp.
- An unfinished assessment must not have a completion timestamp.
- An assessment completion timestamp must not precede its starting timestamp.
- A selected answer option must belong to the corresponding assessment question.

These rules are implemented through model validation and the application workflow. Model `clean()` validation is not automatically executed by every direct ORM save operation.

## Database Design

Strand2Future uses a relational PostgreSQL database hosted through Supabase.

### Main Database Models

| Model | Purpose |
|---|---|
| User | Stores authentication and account information. |
| StudentProfile | Stores additional student profile information. |
| Course | Stores college course information. |
| Subject | Stores course curriculum and subject details. |
| Career | Stores possible career opportunities. |
| Skill | Stores relevant skills. |
| CourseCareer | Associates courses with career opportunities. |
| CourseSkill | Associates courses with relevant skills. |
| AssessmentQuestion | Stores assessment questions. |
| QuestionOption | Stores available answer options. |
| OptionCourseScore | Stores weighted course scoring rules. |
| AssessmentAttempt | Stores student assessment attempts and configuration signatures. |
| AttemptAnswer | Stores selected assessment answers. |
| Recommendation | Stores ranked course recommendations. |
| SavedCourse | Stores student course bookmarks. |
| StudyTopic | Stores the database structure for the planned Advance Study Guide. |

### Database Relationships

- One user can have one student profile.
- One user can have multiple assessment attempts.
- One assessment question can have multiple answer options.
- One answer option can have multiple course scoring rules.
- One assessment attempt can have multiple selected answers.
- One assessment attempt can have multiple recommendations.
- One course can have multiple subjects.
- Courses and careers have a many-to-many relationship.
- Courses and skills have a many-to-many relationship.
- Students can bookmark multiple courses.

### Database Integrity Constraints

| Constraint | Purpose |
|---|---|
| `unique_option_course_score` | Prevents duplicate scoring rules for the same option and course. |
| `unique_attempt_question` | Prevents duplicate answers for the same assessment question. |
| `unique_attempt_recommendation` | Prevents duplicate course recommendations within an assessment attempt. |
| `unique_attempt_recommendation_rank` | Prevents duplicate recommendation ranks within an assessment attempt. |
| `recommendation_rank_positive` | Ensures that recommendation ranks are greater than or equal to one. |
| `unique_student_saved_course` | Prevents duplicate course bookmarks for the same student. |

### Referential Integrity

Foreign key relationships use appropriate deletion behavior to maintain database consistency.

Referenced assessment questions and selected answer options use protected deletion behavior.

Deleting an assessment attempt removes its dependent answer and recommendation records through cascading relationships.

### Transaction Management

Database transactions are used for critical operations, including:

- Account registration
- Profile updates
- Assessment creation
- Assessment answer saving
- Assessment submission
- Recommendation generation
- Assessment deletion

Row-level locking is used in critical assessment operations to reduce conflicting or duplicate requests when supported by the database.

## PD3 Database Migrations

The following migrations were introduced during Project Development 3.

| Application | Migration | Purpose |
|---|---|---|
| assessments | 0002 | Add assessment configuration signatures and protect referenced questions and options. |
| recommendations | 0002 | Add recommendation rank validation and database constraints. |

Both migrations were successfully applied to Supabase PostgreSQL on December 2, 2026.

### Database Migration Verification

| Verification | Result |
|---|---|
| Pre-migration data export | Successful |
| Exported records | 283 |
| Assessment migration | Applied |
| Recommendation migration | Applied |
| Post-migration record count | 283 |
| Record count differences | None |
| Pending migrations | 0 |
| Django system check issues | 0 |

### Verified Database Records

| Record | Count |
|---|---:|
| Courses | 15 |
| Assessment questions | 10 |
| Answer options | 50 |
| Weighted scoring rules | 150 |
| Assessment attempts | 3 |
| Recommendations | 9 |
| Saved courses | 3 |

These counts represent the recorded database verification performed on December 2, 2026.

The pre-migration and post-migration comparison confirmed that the record counts of all exported models were preserved.

This verification does not constitute a field-by-field comparison of database contents.

The database export contains sensitive information and is not included in the public repository.

## User Interface and Design

Strand2Future uses a clean and consistent interface designed to make course exploration and academic planning accessible.

Design elements include:

- Official Strand2Future logo
- Browser favicon
- Green and white color scheme
- Role-based sidebar navigation
- Dashboard summary cards
- Rounded content cards
- Assessment progress indicators
- Ranked recommendation cards
- Responsive page layouts
- Consistent typography and spacing
- Plus Jakarta Sans font
- Form validation and system feedback messages
- Confirmation pages for destructive operations
- Consistent custom error pages

## Project Structure

```text
Strand2Future-Arcena-Rothesa-G08/
|
|-- accounts/
|   |-- migrations/
|   |-- models.py
|   |-- forms.py
|   |-- views.py
|   |-- urls.py
|   |-- decorators.py
|   |-- admin.py
|   `-- tests.py
|
|-- assessments/
|   |-- migrations/
|   |-- management/
|   |   `-- commands/
|   |       `-- seed_assessment.py
|   |-- configuration.py
|   |-- models.py
|   |-- forms.py
|   |-- views.py
|   |-- urls.py
|   |-- admin.py
|   `-- tests.py
|
|-- config/
|   |-- settings.py
|   |-- test_settings.py
|   |-- urls.py
|   `-- wsgi.py
|
|-- core/
|   |-- views.py
|   |-- urls.py
|   |-- error_views.py
|   |-- tests.py
|   |-- test_error_pages.py
|   |-- test_security.py
|   `-- test_data_integrity.py
|
|-- courses/
|   |-- migrations/
|   |-- models.py
|   |-- views.py
|   |-- urls.py
|   |-- admin.py
|   `-- tests.py
|
|-- recommendations/
|   |-- migrations/
|   |-- models.py
|   |-- services.py
|   |-- views.py
|   |-- urls.py
|   |-- admin.py
|   `-- tests.py
|
|-- studyguide/
|   |-- migrations/
|   |-- models.py
|   `-- admin.py
|
|-- static/
|   |-- css/
|   |   `-- style.css
|   `-- images/
|       `-- logo.png
|
|-- templates/
|   |-- accounts/
|   |-- assessment/
|   |-- core/
|   |-- courses/
|   |-- recommendations/
|   |-- base.html
|   |-- error_base.html
|   |-- 403.html
|   |-- 404.html
|   `-- 500.html
|
|-- docs/
|-- .env.example
|-- .gitignore
|-- build.sh
|-- manage.py
|-- requirements.txt
`-- README.md
```

The structure above highlights the main application files and directories.

## Installation and Setup

### Prerequisites

- Python
- Git
- pip
- PostgreSQL or a Supabase database
- A supported web browser

### 1. Clone the Repository

```bash
git clone https://github.com/rothesarcna/Strand2Future-Arcena-Rothesa-G08.git
```

### 2. Open the Project Folder

```bash
cd Strand2Future-Arcena-Rothesa-G08
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

For Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

For macOS or Linux:

```bash
source venv/bin/activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure Environment Variables

Create a `.env` file in the project root directory using `.env.example` as a reference.

For Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Example configuration:

```env
SECRET_KEY=your_django_secret_key
DEBUG=True

DB_NAME=postgres
DB_USER=your_supabase_database_user
DB_PASSWORD=your_supabase_database_password
DB_HOST=your_supabase_database_host
DB_PORT=5432
```

Alternatively, configure the database using a PostgreSQL connection URL:

```env
SECRET_KEY=your_django_secret_key
DEBUG=True
DATABASE_URL=postgresql://username:password@hostname:5432/postgres?sslmode=require
```

Use the actual credentials provided by your database provider.

Generate a Django secret key using:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Use a separate development database whenever possible.

Do not commit `.env` files, database passwords, secret keys, database exports, or other sensitive credentials to GitHub.

### 6. Check the Application

```bash
python manage.py check
```

### 7. Review Database Migrations

```bash
python manage.py showmigrations
python manage.py migrate --plan
```

Back up existing database records before applying schema changes to a populated database.

### 8. Apply Database Migrations

```bash
python manage.py migrate
```

Verify that no migrations remain pending:

```bash
python manage.py migrate --plan
```

### 9. Initialize Assessment Data

For a new development database, run:

```bash
python manage.py seed_assessment
```

The seed command initializes the sample course catalog, assessment questions, answer options, and weighted course scoring rules.

Use this command only when initializing an appropriate development database. Review existing records before running it against a populated database.

### 10. Create an Administrator Account

```bash
python manage.py createsuperuser
```

Follow the terminal instructions to create an administrator account.

Administrator credentials must not be published in the public repository.

### 11. Run the Development Server

```bash
python manage.py runserver
```

Open:

http://127.0.0.1:8000/

## Accessing the System

| Page | Local URL |
|---|---|
| Home | `/` |
| Student Login | `/accounts/login/` |
| Student Registration | `/accounts/register/` |
| Student Dashboard | `/dashboard/` |
| Student Profile | `/accounts/profile/` |
| Course Catalog | `/courses/` |
| Career Assessment | `/assessment/` |
| Assessment History | `/assessment/history/` |
| Assessment Results | `/recommendations/<attempt_id>/` |
| Saved Courses | `/recommendations/saved/` |
| Administrator Dashboard | `/admin-dashboard/` |
| Django Administration | `/admin/` |

Local base URL:

http://127.0.0.1:8000/

Production base URL:

https://strand2future.onrender.com/

Protected pages require authentication and the appropriate account role.

## System Testing

Strand2Future includes automated tests covering the implemented application modules, validation rules, security controls, database integrity, and error handling.

### Testing Coverage

- User registration and authentication
- Student profile management
- Role-based access control
- Assessment creation
- Assessment answer validation
- Draft saving and resuming
- Assessment submission
- Assessment history
- Assessment deletion
- Record ownership
- Recommendation score calculation
- Recommendation ranking
- Duplicate record prevention
- Course catalog and search
- Course bookmarking
- Student and administrator dashboards
- Assessment configuration consistency
- Outdated assessment draft detection
- Duplicate submission prevention
- Protected foreign key relationships
- CSRF protection
- HTTP method restrictions
- Unauthorized record access
- Custom 403 error handling
- Custom 404 error handling
- Custom 500 error handling
- Recommendation rank constraints
- Model-level validation
- Cascading deletion behavior

### Run All Automated Tests

```bash
python manage.py test
```

The standard Django test command automatically selects:

`config/test_settings.py`

The automated testing configuration uses an isolated in-memory SQLite database instead of the Supabase production database.

The isolated test database is created when testing begins and destroyed when testing is completed.

### Run Individual Application Tests

```bash
python manage.py test accounts
```

```bash
python manage.py test assessments
```

```bash
python manage.py test recommendations
```

```bash
python manage.py test courses
```

```bash
python manage.py test core
```

### Run Security Tests

```bash
python manage.py test core.test_security -v 2
```

### Run Error Handling Tests

```bash
python manage.py test core.test_error_pages -v 2
```

### Run Data Integrity Tests

```bash
python manage.py test core.test_data_integrity -v 2
```

### Explicit Testing Configuration

The testing configuration may also be selected explicitly:

```bash
python manage.py test --settings=config.test_settings
```

Do not override the testing configuration with production database settings.

## Automated Test Results

### Test Development Progress

| Development Stage | Passing Tests |
|---|---:|
| PD2 Baseline | 86 |
| PD3 Outstanding Issue Mitigation | 94 |
| PD3 Error Handling | 97 |
| PD3 Security Hardening | 113 |
| PD3 Data Integrity Hardening | 125 |
| PD3 Final Automated Verification | 125 |

### Final PD3 Automated Test Results

| Test Metric | Result |
|---|---|
| PD2 Baseline Tests | 86 |
| Additional PD3 Tests | 39 |
| Total Automated Tests | 125 |
| Passed | 125 |
| Failed | 0 |
| Success Rate | 100% |
| Increase in Test Coverage Count | 45.35% |
| Final Execution Time | 2.565 seconds |
| Django System Check Issues | 0 |
| Test Database Cleanup | Successful |
| Test Date | December 2, 2026 |

### Recorded Terminal Output

```text
System check identified no issues (0 silenced).

Found 125 test(s).
Creating test database for alias 'default'...
System check identified no issues (0 silenced).

----------------------------------------------------------------------
Ran 125 tests in 2.565s

OK

Destroying test database for alias 'default'...
```

The recorded results represent the successful final PD3 automated testing run.

The number of tests represents automated test cases, not a measured percentage of source code coverage.

## Selected Core Feature Tests

| Test | Purpose |
|---|---|
| `test_pd3_new_attempt_has_configuration_signature` | Verifies that new assessment attempts store configuration signatures. |
| `test_pd3_question_change_blocks_draft` | Verifies that changes to assessment questions block outdated signed drafts. |
| `test_pd3_option_change_blocks_submission` | Verifies that changed answer options prevent outdated submissions. |
| `test_pd3_scoring_change_blocks_submission` | Verifies that changed scoring rules prevent outdated submissions. |
| `test_pd3_invalid_action_does_not_save_answers` | Verifies that unsupported actions do not modify assessment answers. |
| `test_pd3_duplicate_submission_preserves_results` | Verifies that duplicate submissions preserve existing recommendations. |
| `test_assessment_requires_login` | Verifies that assessment access requires authentication. |
| `test_other_students_assessment_is_hidden` | Verifies that students cannot access another student's assessment. |
| `test_other_students_assessment_cannot_be_updated` | Verifies that unauthorized assessment updates are blocked. |
| `test_other_students_assessment_cannot_be_deleted` | Verifies that unauthorized assessment deletion is blocked. |
| `test_other_students_results_are_hidden` | Verifies that another student's recommendations cannot be accessed. |
| `test_student_cannot_access_admin_dashboard` | Verifies that student accounts cannot access the administrator dashboard. |
| `test_assessment_post_requires_csrf_token` | Verifies that assessment creation requires CSRF protection. |
| `test_delete_get_does_not_delete_record` | Verifies that GET requests do not delete assessment records. |
| `test_duplicate_recommendation_rank_rejected` | Verifies that duplicate recommendation ranks are rejected. |
| `test_zero_recommendation_rank_rejected` | Verifies that recommendation ranks cannot be zero. |
| `test_duplicate_saved_course_rejected` | Verifies that duplicate course bookmarks are prevented. |
| `test_option_must_belong_to_question` | Verifies model-level answer option consistency. |
| `test_completed_attempt_requires_timestamp` | Verifies completion timestamp validation. |
| `test_attempt_deletion_cascades_related_records` | Verifies cascading deletion of dependent assessment records. |

## Additional System Checks

Check the Django application:

```bash
python manage.py check
```

Check for ungenerated migrations:

```bash
python manage.py makemigrations --check --dry-run
```

Review applied migrations:

```bash
python manage.py showmigrations
```

Review pending migration operations:

```bash
python manage.py migrate --plan
```

Collect static files:

```bash
python manage.py collectstatic --noinput
```

## Manual Testing

Manual testing complements automated testing by verifying the actual user interface, system feedback, and integrated application behavior.

### Manual Testing Scenarios

| Scenario | Expected Result |
|---|---|
| Register a student account | Valid registration creates an account. |
| Submit invalid registration details | Validation messages are displayed. |
| Log in using valid credentials | User is redirected to the appropriate dashboard. |
| Log in using invalid credentials | Authentication error is displayed. |
| View and edit student profile | Valid changes are saved. |
| Start an assessment | An assessment attempt is created or an existing draft is resumed. |
| Save an unfinished assessment | Selected responses are retained. |
| Resume an assessment | Previously saved responses are displayed. |
| Submit an incomplete assessment | Required-answer validation prevents submission. |
| Submit a completed assessment | Three ranked course recommendations are generated. |
| View assessment history | Only the student's own assessment records are displayed. |
| Delete an assessment | Confirmation is required before deletion. |
| Bookmark a course | The course is added to the student's saved courses. |
| Remove a bookmark | The course is removed from the student's saved courses. |
| Access another student's assessment | Access is blocked. |
| Access administrator dashboard as a student | Custom 403 Access Denied page is displayed. |
| Visit a nonexistent URL with DEBUG disabled | Custom 404 Page Not Found is displayed. |

### Recorded Manual Evidence

The following error-handling pages were verified locally:

- Custom 403 Access Denied page
- Custom 404 Page Not Found page with DEBUG disabled

Automated tests additionally verify the custom 500 error page.

The final production deployment must be verified separately after integration into the main branch.

## Security Implementation

The application implements the following security measures.

### Authentication

- Django authentication framework
- Secure password hashing
- Login-required protected routes
- Inactive account restrictions
- POST-only logout

### Authorization

- Role-based access control
- Student-only assessment functionality
- Administrator-only management functionality
- Student-specific record ownership
- Server-side permission verification
- Protection against unauthorized record viewing, updating, and deletion

### Request Security

- CSRF middleware
- CSRF tokens in POST forms
- POST-only destructive operations
- HTTP method restrictions
- Safe redirect destination validation
- Confirmation before assessment deletion

### Data Security

- Django ORM-based database operations
- Server-side input validation
- Database uniqueness constraints
- Database check constraints
- Referential integrity protection
- Atomic database transactions
- Protection against duplicate records

### Environment Security

- Environment-based secret management
- `.env` excluded from Git version control
- Production debugging disabled
- PostgreSQL SSL connections
- Production HTTPS redirects
- Secure session cookies in production
- Secure CSRF cookies in production
- Restricted administrator functionality

### Error Handling Security

- Custom 403 error page
- Custom 404 error page
- Custom 500 error page
- No exposure of internal debugging information through production error pages
- Appropriate HTTP status codes

Sensitive credentials and database exports are excluded from the public repository.

## Performance Improvements

PD3 includes targeted database query improvements to reduce unnecessary database access.

Implemented improvements include:

- Related-object retrieval using `select_related()`
- Related collection retrieval using `prefetch_related()`
- Database aggregation for administrator dashboard statistics
- Efficient assessment history annotations
- Optimized retrieval of saved courses
- Optimized retrieval of course details
- Student-specific dashboard queries

These changes improve query organization and reduce unnecessary related-object lookups.

A formal production load test and comprehensive performance benchmark have not yet been conducted.

## Production Deployment

Strand2Future is deployed using Render and Supabase PostgreSQL.

### Deployment Configuration

| Setting | Configuration |
|---|---|
| Hosting Provider | Render |
| Runtime | Python |
| Database | Supabase PostgreSQL |
| Production Server | Gunicorn |
| Static File Management | WhiteNoise |
| Build Command | `bash build.sh` |
| Start Command | `gunicorn config.wsgi:application --bind 0.0.0.0:$PORT` |

### Production Environment Variables

Configure the required environment variables through the Render dashboard.

| Variable | Purpose |
|---|---|
| SECRET_KEY | Django application secret key |
| DEBUG | Controls application debugging |
| DATABASE_URL | Supabase PostgreSQL connection URL |
| CONN_MAX_AGE | Database connection lifetime |
| PYTHON_VERSION | Python runtime version |

Production debugging must remain disabled:

```env
DEBUG=False
```

The Supabase Session Pooler connection is used to support the production hosting environment.

Actual production credentials must be configured securely and must not be included in the repository.

### Build Process

The deployment build script performs the following operations:

1. Installs project dependencies.
2. Collects application static files.
3. Applies database migrations.
4. Prepares the application for production execution.

### Production Release Verification

Before releasing an updated version:

1. Verify that automated tests pass.
2. Verify that no model changes require additional migrations.
3. Review pending database migration operations.
4. Back up existing database records.
5. Apply required database migrations.
6. Verify database record counts.
7. Merge approved development changes into `main`.
8. Verify the Render deployment.
9. Test essential application functionality through the live website.

### PD3 Release Status

- [x] System hardening implemented
- [x] Automated testing completed
- [x] PostgreSQL migrations applied
- [x] Database record counts verified
- [x] Local custom error pages verified
- [ ] Final PD3 production deployment verification

The final production deployment status should be updated after the main branch release has been successfully verified.

## Version Control and Branching Strategy

The project uses Git and GitHub to support organized development, feature integration, testing, documentation, and release management.

### Main Branches

| Branch | Purpose |
|---|---|
| `main` | Stable release branch |
| `develop` | Integration and development branch |

### PD2 Development Branches

| Branch | Purpose |
|---|---|
| `feature/assessment` | Career assessment workflow |
| `feature/course-recommendation` | Weighted recommendation engine |
| `feature/assessment-history` | Assessment history and CRUD operations |
| `feature/admin-management` | Administrator management |
| `fix/account-integration` | Authentication and role-based access |
| `fix/ui-integration` | Dashboard and saved course integration |
| `test/system-testing` | Automated testing and authorization fixes |
| `feature/render-deployment` | Production deployment configuration |
| `feature/branding` | Official logo and favicon integration |
| `docs/pd2-completion-report` | Project documentation and completion report |

### PD3 Development Branches

| Branch | Purpose |
|---|---|
| `fix/pd2-outstanding-issues` | Assessment configuration consistency and outstanding issue mitigation |
| `hardening/validation-error-handling` | Validation and custom error handling |
| `hardening/access-control` | Authentication, authorization, ownership, CSRF, and HTTP method restrictions |
| `hardening/data-integrity` | Database constraints, query optimization, and isolated testing |
| `test/core-feature-hardening` | Final automated and manual system verification |
| `docs/pd3-hardening-report` | README updates and PD3 hardening report |

### Development Workflow

1. Create a work branch from `develop`.
2. Implement the assigned improvement or defect correction.
3. Test the changes locally.
4. Commit changes using descriptive commit messages.
5. Push the work branch to GitHub.
6. Create a pull request targeting `develop`.
7. Review and merge completed changes.
8. Synchronize subsequent work branches with `develop`.
9. Perform final integrated system verification.
10. Complete the project documentation.
11. Create a final pull request from `develop` into `main`.
12. Merge the stable release.
13. Deploy and verify the application.

Merged branches are retained as evidence of the development process.

## PD2 Outstanding Issues

### ISS-01 - Assessment Configuration Changes

**Severity:** Major

**Original Issue:**

Changes to active assessment questions may affect unfinished assessment attempts.

**PD3 Actions:**

- Introduced assessment configuration signatures.
- Added configuration consistency checks.
- Added outdated signed draft detection.
- Prevented affected signed drafts from being submitted.
- Protected referenced assessment questions and answer options from deletion.
- Added automated regression tests.

**Status:** Mitigated

**Remaining Limitation:**

Complete historical configuration versioning has not yet been implemented. Legacy unsigned drafts cannot recover their original configuration, and concurrent administrator configuration changes are not fully isolated.

### ISS-02 - Professional Validation of Scoring Weights

**Severity:** Major

**Original Issue:**

Assessment scoring weights have not undergone professional career guidance or psychometric validation.

**PD3 Actions:**

- Added a career guidance disclaimer.
- Retained deterministic recommendation scoring rules.
- Added validation and consistency checks for recommendation generation.

**Status:** Open

**Reason:**

Professional validation requires the participation of qualified career guidance professionals and appropriate assessment evaluation.

The issue cannot be fully resolved through software hardening alone.

## Project Development Status

### PD1 - Initial System Development

- [x] Project structure and environment setup
- [x] PostgreSQL database integration
- [x] Student registration and authentication
- [x] Student profile management
- [x] Role-based dashboards
- [x] Course catalog
- [x] Initial user interface

### PD2 - Core Feature Vertical Slice

- [x] Database-driven career assessment
- [x] Assessment answer validation
- [x] Save and resume assessment functionality
- [x] Weighted recommendation engine
- [x] Three ranked course recommendations
- [x] Assessment history
- [x] Assessment CRUD operations
- [x] Course bookmarking
- [x] Administrator management
- [x] Personalized dashboard integration
- [x] Role-based authorization
- [x] Automated system testing
- [x] Supabase database integration
- [x] Initial Render deployment
- [x] Logo and branding integration

### PD3 - System Hardening and Testing

- [x] Review of PD2 outstanding issues
- [x] Assessment configuration consistency checks
- [x] Protection of referenced assessment questions and options
- [x] Duplicate submission prevention
- [x] Server-side input validation
- [x] Business rule enforcement
- [x] Improved success and error messages
- [x] Custom 403 error page
- [x] Custom 404 error page
- [x] Custom 500 error page
- [x] Login-required protected routes
- [x] Server-side role restrictions
- [x] Record ownership enforcement
- [x] CSRF protection verification
- [x] HTTP method restrictions
- [x] Database integrity constraints
- [x] Positive recommendation rank validation
- [x] Unique recommendation rank enforcement
- [x] Model-level validation
- [x] Atomic database operations
- [x] Query optimization
- [x] Isolated automated testing
- [x] 39 additional automated tests
- [x] 125 passing automated tests
- [x] Successful PostgreSQL migrations
- [x] Pre-migration database export
- [x] Post-migration record count verification
- [x] Local error page verification
- [x] README documentation update
- [ ] Final production deployment verification

PD3 strengthens the existing application without introducing new user-facing feature modules.

## Planned Improvements

The following improvements are planned for subsequent development:

- Advance Study Guide user interface and functionality
- Expanded course curriculum information
- Additional career and skills information
- Complete assessment configuration versioning
- Historical scoring rule preservation
- Stronger coordination of concurrent configuration updates
- Professional review of assessment scoring weights
- Additional usability and accessibility improvements
- Expanded user acceptance testing
- PostgreSQL-specific automated integration testing
- Production performance benchmarking
- Additional production security improvements

These improvements are outside the current PD3 hardening scope.

## Known Limitations

- Course recommendations are generated using predefined weighted scoring rules rather than professionally validated psychometric assessments.
- Assessment configuration signatures detect changes but do not provide complete historical configuration versioning.
- Legacy unsigned assessment drafts cannot recover their original assessment configuration.
- Concurrent administrator configuration updates are not fully isolated from assessment processing.
- Model-level validation is not automatically enforced by every direct ORM save operation.
- The Advance Study Guide database structure is available, but the complete user-facing module is not yet implemented.
- Automated tests use an isolated SQLite database and do not replace PostgreSQL-specific integration testing.
- Database migration verification confirms record count preservation rather than complete field-level data equivalence.
- Formal production performance and load testing have not yet been conducted.
- The initial hosting response time may vary depending on Render service availability.

## Project Documentation

Project documentation and development completion reports are maintained in the `docs/` directory.

| Document | Description |
|---|---|
| `Strand2Future-Arcena-Rothesa-G08-PD2.pdf` | Project Development 2 completion report |
| `Strand2Future-Arcena-Rothesa-G08-PD3.pdf` | Project Development 3 hardening report |

The PD2 completion report documents the implemented core feature, validation rules, database relationships, development workflow, screenshots, testing results, and remaining development tasks.

The PD3 hardening report documents outstanding issue mitigation, security improvements, validation, database integrity, automated testing, development branches, supporting evidence, and remaining limitations.

## Developer

**Rothesa V. Arcena**

Cebu Institute of Technology - University

Bachelor of Science in Information Technology

Section G08

GitHub: https://github.com/rothesarcna

## Project Repository

https://github.com/rothesarcna/Strand2Future-Arcena-Rothesa-G08

## Live Website

https://strand2future.onrender.com/

---

**Strand2Future**

*Choose Your Course. Plan Your Future.*
