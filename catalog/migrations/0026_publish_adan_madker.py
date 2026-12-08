from django.db import migrations


def publish_profile(apps, schema_editor):
    teacher = apps.get_model("catalog", "Teacher")
    teacher.objects.using(schema_editor.connection.alias).filter(slug="adan-madker").update(
        name='Adan Madker',
        experience='4 years',
        languages=['English', 'Arabic'],
        image='/assets/adan-madker.webp',
        profile_url='https://www.recitera.com/teachers/adan-madker',
        price='25.00',
        currency='CAD',
        published=True,
        based_in='Kenya',
        specialities=['Tajweed', 'Quran Memorization (Hifz)', 'Teaching Kids'],
        biography='Adan Madker is a Quran teacher based in Kenya with four years of teaching experience. Adan teaches Tajweed and Quran memorization in English and Arabic and offers lessons for children.',
    )


class Migration(migrations.Migration):
    dependencies = [("catalog", "0025_aasiyah_hendricks_portrait")]
    operations = [migrations.RunPython(publish_profile, migrations.RunPython.noop)]
