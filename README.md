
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

## Project Information

| Information | Details |
|---|---|
| System Name | Strand2Future |
| Developer | Rothesa V. Arcena |
| Section | G08 |
| Institution | Cebu Institute of Technology – University |
| Development Phase | PD2 – Core Feature Vertical Slice |
| Deployment Platform | Render |
| Database Provider | Supabase |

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

### 2. Career Assessment

- Database-driven assessment questions
- Multiple-choice answer options
- Interest and skills assessment
- Live assessment progress indicator
- Save unfinished assessment responses
- Resume existing assessment attempts
- Final assessment submission
- Required-answer validation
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

### 4. Assessment History

- View previous assessment attempts
- Identify completed and unfinished assessments
- Resume unfinished assessments
- Review previously generated recommendations
- Delete assessment records with confirmation
- Student-specific assessment history

### 5. Course Catalog

- Browse 15 college courses
- Search available courses
- View course descriptions
- View course duration
- Explore curriculum and subject information
- Discover related career opportunities
- Explore relevant skills

### 6. Saved Courses

- Bookmark courses from the course catalog
- Bookmark recommended courses
- View personal saved course collections
- Remove saved courses
- Prevent duplicate bookmarks
- Restrict saved course access to the account owner

### 7. Student Dashboard

- Personalized dashboard
- Available course statistics
- Completed assessment statistics
- Saved course statistics
- Resume unfinished assessments
- Access recent recommendations
- Access recently saved courses
- Quick navigation to system features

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

## Core Feature – PD2

### Career Assessment and Personalized Course Recommendation

The core feature implemented during Project Development 2 is the Career Assessment and Personalized Course Recommendation module.

This module provides a complete vertical slice connecting the user interface, Django forms, views, business logic, database models, and PostgreSQL database.

### User Flow

1. The student registers or logs into an existing account.
2. The student accesses the personalized dashboard.
3. The student starts a career assessment.
4. The system retrieves active assessment questions and answer options.
5. The student answers the assessment questions.
6. The student may save unfinished responses and resume later.
7. The student submits the completed assessment.
8. The system validates all required answers.
9. The recommendation engine calculates weighted course scores.
10. The system ranks and stores the three highest-ranked courses.
11. The student views personalized course recommendations.
12. The student explores or bookmarks recommended courses.
13. The student can review or delete previous assessment attempts.

## CRUD Operations

| Operation | Implementation |
|---|---|
| Create | Start a new assessment attempt and create answer records. |
| Read | View assessment questions, saved responses, recommendations, and assessment history. |
| Update | Modify and save answers in an unfinished assessment. |
| Delete | Delete an owned assessment attempt through a confirmation page. |

Completed assessment answers cannot be modified to preserve the consistency of generated recommendations.

## Recommendation Algorithm

Strand2Future uses a rule-based weighted scoring algorithm to generate personalized course recommendations.

The algorithm performs the following operations:

1. Retrieves the student's selected assessment answers.
2. Retrieves the course scoring rules associated with each answer.
3. Calculates the accumulated weighted score for each eligible course.
4. Ranks courses according to their total scores.
5. Resolves tied scores using consistent tie-breaking rules.
6. Selects the three highest-ranked eligible courses.
7. Generates recommendation explanations.
8. Stores the recommendations in the database.
9. Marks the assessment attempt as completed.

The recommendation engine is implemented in:

`recommendations/services.py`

The recommendations are intended to support academic exploration and decision-making. They are not a substitute for professional career guidance.

## Validation and Business Rules

- Only authenticated students can take career assessments.
- All active assessment questions must be answered before final submission.
- Unfinished assessment responses may be saved.
- Selected answers must belong to their corresponding questions.
- Each question can have only one selected answer per assessment attempt.
- Students can only access and manage their own assessment records.
- Completed assessments cannot be modified.
- Course recommendations follow configured weighted scoring rules.
- At least three eligible courses must be available before assessment completion.
- Only the three highest-ranked courses are recommended.
- Duplicate recommendations and saved courses are prevented.
- Database transactions maintain assessment and recommendation consistency.
- Administrator management is restricted to authorized accounts.
- Data-changing operations use POST requests and CSRF protection.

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
| AssessmentAttempt | Stores student assessment attempts. |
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

## Project Structure

```text
Strand2Future-Arcena-Rothesa-G08/
│
├── accounts/
│   ├── migrations/
│   ├── models.py
│   ├── forms.py
│   ├── views.py
│   ├── urls.py
│   ├── decorators.py
│   ├── admin.py
│   └── tests.py
│
├── assessments/
│   ├── migrations/
│   ├── management/
│   │   └── commands/
│   │       └── seed_assessment.py
│   ├── models.py
│   ├── forms.py
│   ├── views.py
│   ├── urls.py
│   ├── admin.py
│   └── tests.py
│
├── config/
│   ├── settings.py
│   ├── test_settings.py
│   ├── urls.py
│   └── wsgi.py
│
├── core/
│   ├── views.py
│   ├── urls.py
│   └── tests.py
│
├── courses/
│   ├── migrations/
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   ├── admin.py
│   └── tests.py
│
├── recommendations/
│   ├── migrations/
│   ├── models.py
│   ├── services.py
│   ├── views.py
│   ├── urls.py
│   ├── admin.py
│   └── tests.py
│
├── studyguide/
│   ├── migrations/
│   ├── models.py
│   └── admin.py
│
├── static/
│   ├── css/
│   │   └── style.css
│   └── images/
│       └── logo.png
│
├── templates/
│   ├── accounts/
│   ├── assessment/
│   ├── core/
│   ├── courses/
│   ├── recommendations/
│   └── base.html
│
├── docs/
├── .env.example
├── .gitignore
├── build.sh
├── manage.py
├── requirements.txt
└── README.md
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

Activate the virtual environment on Windows PowerShell:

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
DATABASE_URL=postgresql://username:password@hostname:5432/postgres?sslmode=require
```

Use the actual credentials provided by your database provider.

Do not commit `.env` files, database passwords, secret keys, or other sensitive credentials to GitHub.

### 6. Apply Database Migrations

```bash
python manage.py migrate
```

### 7. Initialize Assessment Data

For a new development database, run:

```bash
python manage.py seed_assessment
```

The seed command initializes the sample course catalog, assessment questions, answer options, and weighted course scoring rules.

Use this command only when initializing an appropriate development database. Review existing records before running it against a populated database.

### 8. Create an Administrator Account

```bash
python manage.py createsuperuser
```

Follow the terminal instructions to create an administrator account.

### 9. Run the Development Server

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

## System Testing

Strand2Future includes automated tests covering the implemented application modules.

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

### Run Automated Tests

```bash
python manage.py test --settings=config.test_settings
```

The automated testing configuration uses an isolated SQLite database to avoid modifying the Supabase production database.

### Automated Test Results

| Test Metric | Result |
|---|---|
| Total Automated Tests | 86 |
| Passed | 86 |
| Failed | 0 |
| Success Rate | 100% |

These results represent the recorded PD2 automated testing run.

### Additional System Checks

```bash
python manage.py check
```

```bash
python manage.py makemigrations --check --dry-run
```

```bash
python manage.py showmigrations
```

Production functionality should also be verified through manual testing of the deployed application.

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
| DATABASE_URL | Supabase PostgreSQL connection URL |
| CONN_MAX_AGE | Database connection lifetime |
| PYTHON_VERSION | Python runtime version |

Production debugging is disabled.

The Supabase Session Pooler connection is used to support the production hosting environment.

### Build Process

The deployment build script performs the following operations:

1. Installs project dependencies.
2. Collects application static files.
3. Applies database migrations.
4. Prepares the application for production execution.

## Version Control and Branching Strategy

The project uses Git and GitHub to support organized development, feature integration, testing, and release management.

### Main Branches

| Branch | Purpose |
|---|---|
| `main` | Stable release branch |
| `develop` | Integration and development branch |

### Development Branches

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

### Development Workflow

1. Create a development branch from `develop`.
2. Implement the assigned feature or improvement.
3. Test the changes locally.
4. Commit and push changes to GitHub.
5. Create a pull request for integration.
6. Review and merge completed changes.
7. Integrate stable development changes into `main`.
8. Deploy and verify the application.

Merged branches are retained as evidence of the development process.

## Security Implementation

The application implements the following security measures:

- Django password hashing
- Environment-based secret management
- Role-based access control
- Login-required protected routes
- Student-specific record ownership
- CSRF protection
- POST-based data-changing operations
- Database integrity constraints
- Form and service-level validation
- PostgreSQL SSL connections
- Disabled production debugging
- Restricted administrator functionality

Sensitive credentials are excluded from the public repository.

## Project Development Status

### PD1 – Initial System Development

- [x] Project structure and environment setup
- [x] PostgreSQL database integration
- [x] Student registration and authentication
- [x] Student profile management
- [x] Role-based dashboards
- [x] Course catalog
- [x] Initial user interface

### PD2 – Core Feature Vertical Slice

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

## Planned Improvements

The following improvements are planned for subsequent development:

- Advance Study Guide user interface and functionality
- Expanded course curriculum information
- Additional career and skills information
- Assessment question and scoring rule versioning
- Professional review of assessment scoring weights
- Additional usability and accessibility improvements
- Expanded user acceptance testing
- Additional production security and performance improvements

## Known Limitations

- Course recommendations are generated using predefined weighted scoring rules rather than professionally validated psychometric assessments.
- Changes to active assessment questions may affect unfinished assessment attempts.
- The Advance Study Guide database structure is available, but the complete user-facing module is not yet implemented.
- Automated tests use an isolated SQLite database and do not replace PostgreSQL production testing.
- The initial hosting response time may vary depending on Render service availability.

## Project Documentation

Project documentation and development completion reports are maintained in the `docs/` directory.

The PD2 completion report documents the implemented features, validation rules, database relationships, development workflow, screenshots, testing results, and remaining development tasks.

## Developer

**Rothesa V. Arcena**

Cebu Institute of Technology – University

Bachelor of Science in Information Technology

GitHub: https://github.com/rothesarcna

## Project Repository

https://github.com/rothesarcna/Strand2Future-Arcena-Rothesa-G08

## Live Website

https://strand2future.onrender.com/

---

**Strand2Future**

*Choose Your Course. Plan Your Future.*
