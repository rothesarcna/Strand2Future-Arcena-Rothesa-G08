from django.db import migrations, models
from django.core.validators import MinValueValidator

SOFT = ['Active Listening', 'Attention to Detail', 'Business Communication', 'Communication', 'Critical Thinking', 'Innovation', 'Leadership', 'Negotiation', 'Patient Communication', 'Problem Solving', 'Public Speaking']
TECHNICAL = ['Algorithm Design', 'Assessment Design', 'Behavioral Analysis', 'Business Analysis', 'Business Planning', 'Child Development', 'Circuit Analysis', 'Classroom Management', 'Computer Networking', 'Content Writing', 'Curriculum Development', 'Data Analysis', 'Data Structures', 'Database Management', 'Digital Storytelling', 'Electrical Safety', 'Engineering Mathematics', 'Financial Accounting', 'Financial Analysis', 'Financial Planning', 'Health Assessment', 'Healthcare Documentation', 'Infection Prevention', 'Instructional Design', 'Laboratory Safety', 'Lesson Planning', 'Market Research', 'Marketing', 'Mathematical Reasoning', 'Mechanical Design', 'Media Literacy', 'Numerical Reasoning', 'Process Modeling', 'Programming', 'Project Management', 'Quality Control', 'Research Methods', 'Scientific Observation', 'Spatial Reasoning', 'Specimen Handling', 'Spreadsheet Management', 'Strategic Planning', 'Structural Analysis', 'Technical Drawing', 'Thermodynamics', 'Troubleshooting', 'Web Development']


def classify_skills(apps, schema_editor):
    Skill = apps.get_model('courses', 'Skill')
    qs = Skill.objects.using(schema_editor.connection.alias)
    qs.filter(name__in=SOFT, category='').update(category='Soft')
    qs.filter(name__in=TECHNICAL, category='').update(category='Technical')


class Migration(migrations.Migration):
    dependencies = [('courses', '0005_coursecareer_course_careers_courseskill_and_more')]
    operations = [
        migrations.AlterField(model_name='subject', name='subject_code', field=models.CharField(max_length=20)),
        migrations.AlterField(model_name='subject', name='year_level', field=models.PositiveSmallIntegerField(validators=[MinValueValidator(1)])),
        migrations.AddField(model_name='subject', name='units', field=models.PositiveSmallIntegerField(default=3, validators=[MinValueValidator(1)])),
        migrations.AlterModelOptions(name='subject', options={'ordering': ['year_level', 'semester', 'subject_code']}),
        migrations.AddConstraint(model_name='subject', constraint=models.UniqueConstraint(fields=['course', 'subject_code'], name='unique_course_subject_code')),
        migrations.AddConstraint(model_name='subject', constraint=models.CheckConstraint(condition=~models.Q(subject_code=''), name='subject_code_nonempty')),
        migrations.AddConstraint(model_name='subject', constraint=models.CheckConstraint(condition=models.Q(year_level__gte=1), name='subject_year_positive')),
        migrations.AddConstraint(model_name='subject', constraint=models.CheckConstraint(condition=models.Q(units__gte=1), name='subject_units_positive')),
        migrations.AddConstraint(model_name='subject', constraint=models.CheckConstraint(condition=models.Q(semester__in=['1st Semester', '2nd Semester', 'Summer']), name='subject_valid_semester')),
        migrations.AddField(model_name='skill', name='category', field=models.CharField(max_length=10, choices=[('Technical', 'Technical'), ('Soft', 'Soft')], blank=True, default='')),
        migrations.AddConstraint(model_name='skill', constraint=models.CheckConstraint(condition=models.Q(category__in=['', 'Technical', 'Soft']), name='skill_valid_category')),
        migrations.RunPython(classify_skills, migrations.RunPython.noop),
    ]
