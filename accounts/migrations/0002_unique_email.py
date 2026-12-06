from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [("accounts", "0001_initial"), ("auth", "0012_alter_user_first_name_max_length")]
    operations = [migrations.RunSQL(
        "CREATE UNIQUE INDEX accounts_unique_email_ci ON auth_user (LOWER(TRIM(email))) WHERE TRIM(email) <> ''",
        "DROP INDEX accounts_unique_email_ci",
    )]
