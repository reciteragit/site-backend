from django.db import migrations
from django.utils import timezone


VIDEOS = {
    "Al-Humazah": ("Al-Humazah", "WCKXBfqPMGc"),
    "Al-Fil": ("Al-Fil", "83fYpuOpGhc"),
    "Al-Falaq": ("Al-Falaq", "_79AQHbRvRY"),
    "Al-Asr": ("Al-Asr", "fz3ZZcna_Jw"),
    "Al-Kawthar": ("Al-Kawthar", "eTYXBTjupi0"),
    "Al-Maun": ("Al-Ma‘un", "GjJrgTCAGy4"),
    "Al-Masad": ("Al-Masad", "WlvhviH7V9I"),
    "An-Nas": ("An-Nas", "5lo8CDijQxA"),
    "An-Nasr": ("An-Nasr", "2FyUblQyYWk"),
}


def update_article(apps, schema_editor):
    posts = apps.get_model("catalog", "BlogPost").objects.using(schema_editor.connection.alias)
    post = posts.filter(slug="pray-salah-on-time-short-surahs").first()
    if not post:
        return
    body = post.body
    for query, (surah, video_id) in VIDEOS.items():
        original = f"[Find {surah} on Recitera’s YouTube channel](https://www.youtube.com/@Recitera.official/search?query={query})"
        direct = f"[Watch the {surah} lesson on YouTube](https://www.youtube.com/watch?v={video_id})"
        body = body.replace(original, direct)
    if body != post.body:
        posts.filter(pk=post.pk).update(body=body, updated_at=timezone.now())


class Migration(migrations.Migration):
    dependencies = [("catalog", "0028_publish_praying_salah_on_time")]
    operations = [migrations.RunPython(update_article, migrations.RunPython.noop)]
