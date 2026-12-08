from django.db import migrations


def use_portrait(apps, schema_editor):
    teacher = apps.get_model("catalog", "Teacher")
    teacher.objects.using(schema_editor.connection.alias).filter(
        slug="aasiyah-hendricks", image="/assets/teacher-placeholder.svg",
    ).update(image="/assets/aasiyah-hendricks.webp")


class Migration(migrations.Migration):
    dependencies = [("catalog", "0024_optimize_teacher_portraits")]
    operations = [migrations.RunPython(use_portrait, migrations.RunPython.noop)]
