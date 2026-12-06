from django.db import migrations


def install(apps, schema_editor):
    vendor = schema_editor.connection.vendor
    with schema_editor.connection.cursor() as cursor:
        cursor.execute("SELECT COUNT(*) FROM assessments_attemptanswer a JOIN assessments_questionoption o ON a.selected_option_id=o.id WHERE a.question_id<>o.question_id")
        if cursor.fetchone()[0]:
            raise RuntimeError("Existing mismatched assessment answers must be resolved first.")
    if vendor == "postgresql":
        schema_editor.execute("ALTER TABLE assessments_questionoption ADD CONSTRAINT assessment_option_question_pair UNIQUE (question_id, id)")
        schema_editor.execute("ALTER TABLE assessments_attemptanswer ADD CONSTRAINT assessment_answer_option_pair FOREIGN KEY (question_id, selected_option_id) REFERENCES assessments_questionoption (question_id, id)")
    elif vendor == "sqlite":
        for event in ("INSERT", "UPDATE"):
            schema_editor.execute(f"CREATE TRIGGER assessment_answer_pair_{event.lower()} BEFORE {event} ON assessments_attemptanswer WHEN NOT EXISTS (SELECT 1 FROM assessments_questionoption WHERE id=NEW.selected_option_id AND question_id=NEW.question_id) BEGIN SELECT RAISE(ABORT, 'Selected option must belong to question'); END")
        schema_editor.execute("CREATE TRIGGER assessment_option_pair_update BEFORE UPDATE OF question_id ON assessments_questionoption WHEN EXISTS (SELECT 1 FROM assessments_attemptanswer WHERE selected_option_id=OLD.id AND question_id<>NEW.question_id) BEGIN SELECT RAISE(ABORT, 'Referenced option cannot change question'); END")
    else:
        raise RuntimeError(f"Unsupported database: {vendor}")


def uninstall(apps, schema_editor):
    if schema_editor.connection.vendor == "postgresql":
        schema_editor.execute("ALTER TABLE assessments_attemptanswer DROP CONSTRAINT assessment_answer_option_pair")
        schema_editor.execute("ALTER TABLE assessments_questionoption DROP CONSTRAINT assessment_option_question_pair")
    elif schema_editor.connection.vendor == "sqlite":
        for name in ("assessment_answer_pair_insert", "assessment_answer_pair_update", "assessment_option_pair_update"):
            schema_editor.execute(f"DROP TRIGGER {name}")


class Migration(migrations.Migration):
    dependencies = [("assessments", "0002_assessmentattempt_configuration_signature_and_more")]
    operations = [migrations.RunPython(install, uninstall)]
