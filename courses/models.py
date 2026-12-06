
from django.db import models
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db.models.functions import Lower, Trim


class Course(models.Model):
    is_active = models.BooleanField(default=True)
    name = models.CharField(max_length=150, unique=True)
    abbreviation = models.CharField(max_length=20)
    description = models.TextField()
    duration_years = models.PositiveSmallIntegerField(
        null=True,
        blank=True
    )

    careers = models.ManyToManyField(
        'Career',
        through='CourseCareer',
        related_name='courses'
    )

    skills = models.ManyToManyField(
        'Skill',
        through='CourseSkill',
        related_name='courses'
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(Lower(Trim("abbreviation")), name="course_code_unique_ci"),
            models.CheckConstraint(condition=models.Q(abbreviation__regex=r"\S"), name="course_code_required"),
        ]

    def __str__(self):
        return self.name


class Subject(models.Model):

    SEMESTER_CHOICES = [
        ('1st Semester', '1st Semester'),
        ('2nd Semester', '2nd Semester'),
    ]

    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name='subjects'
    )

    subject_code = models.CharField(max_length=20)
    subject_name = models.CharField(max_length=150)
    year_level = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(4)])
    units = models.PositiveSmallIntegerField(default=3, validators=[MinValueValidator(1)])
    semester = models.CharField(
        max_length=20,
        choices=SEMESTER_CHOICES
    )
    description = models.TextField(blank=True)

    class Meta:
        ordering = ['year_level', 'semester', 'subject_code']
        constraints = [
            models.UniqueConstraint(fields=['course', 'subject_code'], name='unique_course_subject_code'),
            models.CheckConstraint(condition=~models.Q(subject_code=''), name='subject_code_nonempty'),
            models.CheckConstraint(condition=models.Q(year_level__range=(1, 4)), name='subject_year_positive'),
            models.CheckConstraint(condition=models.Q(units__gte=1), name='subject_units_positive'),
            models.CheckConstraint(condition=models.Q(semester__in=['1st Semester', '2nd Semester']), name='subject_valid_semester'),
        ]

    def clean(self):
        super().clean()
        errors = {}
        if not self.subject_code.strip():
            errors['subject_code'] = 'Subject code is required.'
        if self.course_id and self.year_level and self.course.duration_years and self.year_level > self.course.duration_years:
            errors['year_level'] = 'Year level cannot exceed course duration.'
        if errors:
            raise ValidationError(errors)

    def __str__(self):
        return self.subject_name


class Career(models.Model):
    title = models.CharField(max_length=150, unique=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.title


class Skill(models.Model):
    CATEGORY_CHOICES = [('Technical', 'Technical'), ('Soft', 'Soft')]
    category = models.CharField(max_length=10, choices=CATEGORY_CHOICES)

    class Meta:
        constraints = [models.CheckConstraint(condition=models.Q(category__in=['Technical', 'Soft']), name='skill_valid_category')]

    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name


class CourseCareer(models.Model):
    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE
    )
    career = models.ForeignKey(
        Career,
        on_delete=models.CASCADE
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['course', 'career'],
                name='unique_course_career'
            )
        ]

    def __str__(self):
        return f"{self.course.name} - {self.career.title}"


class CourseSkill(models.Model):
    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE
    )
    skill = models.ForeignKey(
        Skill,
        on_delete=models.CASCADE
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['course', 'skill'],
                name='unique_course_skill'
            )
        ]

    def __str__(self):
        return f"{self.course.name} - {self.skill.name}"
