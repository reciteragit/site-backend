from django.db import migrations


def set_portrait(apps, schema_editor):
    teacher = apps.get_model("catalog", "Teacher")
    teacher.objects.using(schema_editor.connection.alias).filter(
        slug="adiba-sadaf",
        image="/assets/teacher-placeholder.svg",
    ).update(image="/assets/adiba-sadaf.webp")


class Migration(migrations.Migration):
    dependencies = [("catalog", "0021_hide_requested_teachers")]
    operations = [migrations.RunPython(set_portrait, migrations.RunPython.noop)]
