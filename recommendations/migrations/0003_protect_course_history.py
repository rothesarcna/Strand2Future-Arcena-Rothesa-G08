from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    dependencies = [("courses", "0008_course_is_active"), ("recommendations", "0002_alter_recommendation_rank_and_more")]
    operations = [
        migrations.AlterField(model_name="recommendation", name="course", field=models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="recommendations", to="courses.course")),
        migrations.AlterField(model_name="savedcourse", name="course", field=models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="saved_by_students", to="courses.course")),
    ]
