from django.db import migrations


PORTRAITS = {
    "/assets/selsebil.jpg": "/assets/selsebil.webp",
    "/assets/mohammed.jpg": "/assets/mohammed.webp",
    "/assets/abozar.jpg": "/assets/abozar.webp",
    "/assets/fatima.png": "/assets/fatima.webp",
    "/assets/amin.jpg": "/assets/amin.webp",
    "/assets/hala-kurdi.png": "/assets/hala-kurdi.webp",
    "/assets/ahmed-ayman-elshazly.png": "/assets/ahmed-ayman-elshazly.webp",
    "/assets/mariam-al-khatib.png": "/assets/mariam-al-khatib.webp",
    "/assets/youssef-benali.png": "/assets/youssef-benali.webp",
    "/assets/muhammad-dowek.png": "/assets/muhammad-dowek.webp",
    "/assets/leyla-hosseini.png": "/assets/leyla-hosseini.webp",
    "/assets/amin-zahedi.png": "/assets/amin-zahedi.webp",
    "/assets/ahmed-elbaz.png": "/assets/ahmed-elbaz.webp",
}


def use_webp_portraits(apps, schema_editor):
    teachers = apps.get_model("catalog", "Teacher").objects.using(schema_editor.connection.alias)
    for original, optimized in PORTRAITS.items():
        teachers.filter(image=original).update(image=optimized)


class Migration(migrations.Migration):
    dependencies = [("catalog", "0023_publish_rayyan_yousaf")]
    operations = [migrations.RunPython(use_webp_portraits, migrations.RunPython.noop)]
