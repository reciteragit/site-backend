from django.db import migrations


def publish_profile(apps, schema_editor):
    teacher = apps.get_model("catalog", "Teacher")
    teacher.objects.using(schema_editor.connection.alias).filter(slug="rayyan-yousaf").update(
        name="Rayyan Yousaf",
        experience="1.5 years",
        languages=["English", "Urdu"],
        image="/assets/rayyan-yousaf.webp",
        profile_url="https://www.recitera.com/teachers/rayyan-yousaf",
        price="20.00",
        currency="CAD",
        published=True,
        based_in="Pakistan",
        specialities=["Qaida and Quran Reading (Nazra)", "Tajweed", "Quran Memorization (Hifz)"],
        biography=(
            "Rayyan Yousaf teaches Quran reading, Tajweed, and memorization to children and adults "
            "in English and Urdu. Rayyan has memorized the Quran and completed a Tajweed course. "
            "Lessons cover Qaida and Nazra and help students build clear pronunciation and confidence in recitation."
        ),
    )


class Migration(migrations.Migration):
    dependencies = [("catalog", "0022_adiba_sadaf_portrait")]
    operations = [migrations.RunPython(publish_profile, migrations.RunPython.noop)]
