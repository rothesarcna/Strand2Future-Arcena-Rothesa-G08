from django.db import migrations, models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db.models.functions import Lower, Trim


class Migration(migrations.Migration):
    dependencies = [("courses", "0006_curriculum_foundation")]
    operations = [
        migrations.AlterField(model_name="course", name="abbreviation", field=models.CharField(max_length=20)),
        migrations.AddConstraint(model_name="course", constraint=models.UniqueConstraint(Lower(Trim("abbreviation")), name="course_code_unique_ci")),
        migrations.AddConstraint(model_name="course", constraint=models.CheckConstraint(condition=models.Q(abbreviation__regex=r"\S"), name="course_code_required")),
        migrations.RemoveConstraint(model_name="subject", name="subject_year_positive"),
        migrations.RemoveConstraint(model_name="subject", name="subject_valid_semester"),
        migrations.AlterField(model_name="subject", name="year_level", field=models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(4)])),
        migrations.AlterField(model_name="subject", name="semester", field=models.CharField(max_length=20, choices=[("1st Semester", "1st Semester"), ("2nd Semester", "2nd Semester")])),
        migrations.AddConstraint(model_name="subject", constraint=models.CheckConstraint(condition=models.Q(year_level__range=(1, 4)), name="subject_year_positive")),
        migrations.AddConstraint(model_name="subject", constraint=models.CheckConstraint(condition=models.Q(semester__in=["1st Semester", "2nd Semester"]), name="subject_valid_semester")),
        migrations.RemoveConstraint(model_name="skill", name="skill_valid_category"),
        migrations.AlterField(model_name="skill", name="category", field=models.CharField(max_length=10, choices=[("Technical", "Technical"), ("Soft", "Soft")])),
        migrations.AddConstraint(model_name="skill", constraint=models.CheckConstraint(condition=models.Q(category__in=["Technical", "Soft"]), name="skill_valid_category")),
    ]
