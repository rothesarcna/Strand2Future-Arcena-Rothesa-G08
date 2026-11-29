
from django.core.management.base import BaseCommand
from django.db import transaction

from courses.models import Course
from assessments.models import (
    AssessmentQuestion,
    QuestionOption,
    OptionCourseScore
)


COURSES = [
    (
        'BS Information Technology',
        'BSIT',
        'Computing, software development and information systems.'
    ),
    (
        'BS Computer Science',
        'BSCS',
        'Algorithms, programming and computational problem-solving.'
    ),
    (
        'BS Information Systems',
        'BSIS',
        'Business processes and information technology solutions.'
    ),
    (
        'BS Civil Engineering',
        'BSCE',
        'Infrastructure, construction and structural design.'
    ),
    (
        'BS Mechanical Engineering',
        'BSME',
        'Mechanical systems, machines and manufacturing.'
    ),
    (
        'BS Electrical Engineering',
        'BSEE',
        'Electrical systems, circuits and power technologies.'
    ),
    (
        'BS Nursing',
        'BSN',
        'Patient care, health promotion and clinical practice.'
    ),
    (
        'BS Psychology',
        'BSPsych',
        'Human behavior, mental processes and research.'
    ),
    (
        'BS Medical Technology',
        'BSMT',
        'Clinical laboratory science and diagnostic testing.'
    ),
    (
        'BS Accountancy',
        'BSA',
        'Accounting, auditing and financial reporting.'
    ),
    (
        'BS Business Administration',
        'BSBA',
        'Business operations, management and marketing.'
    ),
    (
        'BS Entrepreneurship',
        'BSEntrep',
        'Business creation, innovation and enterprise management.'
    ),
    (
        'Bachelor of Elementary Education',
        'BEEd',
        'Teaching and learning in elementary education.'
    ),
    (
        'Bachelor of Secondary Education',
        'BSEd',
        'Teaching and subject specialization in secondary education.'
    ),
    (
        'BA Communication',
        'BAComm',
        'Media, communication, writing and public relations.'
    ),
]


GROUPS = {
    'technology': ['BSIT', 'BSCS', 'BSIS'],
    'engineering': ['BSCE', 'BSME', 'BSEE'],
    'health': ['BSN', 'BSPsych', 'BSMT'],
    'business': ['BSA', 'BSBA', 'BSEntrep'],
    'education': ['BEEd', 'BSEd', 'BAComm'],
}


QUESTIONS = [

    (
        'Which activity do you enjoy the most?',
        'Interests',
        [
            ('Creating websites or computer programs', 'technology'),
            ('Building or designing physical structures', 'engineering'),
            ('Helping people improve their health', 'health'),
            ('Planning businesses and managing money', 'business'),
            ('Teaching or communicating ideas', 'education'),
        ]
    ),

    (
        'Which subject interests you the most?',
        'Academic Preferences',
        [
            ('Computer and technology subjects', 'technology'),
            ('Mathematics and physics', 'engineering'),
            ('Biology and health sciences', 'health'),
            ('Accounting and business mathematics', 'business'),
            ('Languages and communication', 'education'),
        ]
    ),

    (
        'What type of problem do you enjoy solving?',
        'Problem Solving',
        [
            ('Software and technical problems', 'technology'),
            ('Design and construction problems', 'engineering'),
            ('Health and human behavior problems', 'health'),
            ('Financial and business problems', 'business'),
            ('Learning and communication problems', 'education'),
        ]
    ),

    (
        'Which working environment appeals to you?',
        'Work Preferences',
        [
            ('Technology company or computer laboratory', 'technology'),
            ('Engineering site or design laboratory', 'engineering'),
            ('Hospital, clinic or research laboratory', 'health'),
            ('Business office or startup', 'business'),
            ('School or media organization', 'education'),
        ]
    ),

    (
        'Which skill would you like to develop?',
        'Skills',
        [
            ('Programming and software development', 'technology'),
            ('Technical design and engineering', 'engineering'),
            ('Patient care and scientific research', 'health'),
            ('Leadership and financial management', 'business'),
            ('Teaching and public speaking', 'education'),
        ]
    ),

    (
        'What kind of project would you prefer?',
        'Project Preferences',
        [
            ('Developing a mobile application', 'technology'),
            ('Designing a sustainable building', 'engineering'),
            ('Organizing a health awareness program', 'health'),
            ('Launching a small business', 'business'),
            ('Creating educational materials', 'education'),
        ]
    ),

    (
        'What achievement would make you proud?',
        'Personal Values',
        [
            ('Creating useful digital solutions', 'technology'),
            ('Building safe and innovative structures', 'engineering'),
            ('Improving the well-being of others', 'health'),
            ('Managing a successful organization', 'business'),
            ('Helping others learn and grow', 'education'),
        ]
    ),

    (
        'Which tool would you most enjoy using?',
        'Technical Preferences',
        [
            ('Programming software and computers', 'technology'),
            ('Engineering design tools', 'engineering'),
            ('Medical and laboratory equipment', 'health'),
            ('Financial and business analysis tools', 'business'),
            ('Presentation and learning materials', 'education'),
        ]
    ),

    (
        'Which career area would you like to explore?',
        'Career Interests',
        [
            ('Software and information technology', 'technology'),
            ('Engineering and infrastructure', 'engineering'),
            ('Healthcare and human services', 'health'),
            ('Finance and business management', 'business'),
            ('Education and communication', 'education'),
        ]
    ),

    (
        'How would you like to contribute to society?',
        'Future Goals',
        [
            ('Develop technology that improves daily life', 'technology'),
            ('Create reliable infrastructure and machines', 'engineering'),
            ('Support healthier communities', 'health'),
            ('Create jobs and business opportunities', 'business'),
            ('Educate and inspire other people', 'education'),
        ]
    ),

]


class Command(BaseCommand):

    help = 'Seed courses and sample career assessment data'

    @transaction.atomic
    def handle(self, *args, **options):

        course_map = {}

        for name, abbreviation, description in COURSES:

            course = Course.objects.filter(
                abbreviation=abbreviation
            ).first()

            if not course:

                course, _ = Course.objects.get_or_create(
                    name=name,
                    defaults={
                        'abbreviation': abbreviation,
                        'description': description,
                        'duration_years': 4
                    }
                )

            course_map[abbreviation] = course

        for order, data in enumerate(QUESTIONS, start=1):

            question_text, category, choices = data

            question, _ = (
                AssessmentQuestion.objects.get_or_create(
                    question_text=question_text,
                    defaults={
                        'category': category,
                        'order': order,
                        'is_active': True
                    }
                )
            )

            for option_text, group in choices:

                option, _ = (
                    QuestionOption.objects.get_or_create(
                        question=question,
                        option_text=option_text
                    )
                )

                for abbreviation in GROUPS[group]:

                    OptionCourseScore.objects.get_or_create(
                        option=option,
                        course=course_map[abbreviation],
                        defaults={'score': 3}
                    )

        self.stdout.write(
            self.style.SUCCESS(
                'Assessment sample data created successfully.'
            )
        )
