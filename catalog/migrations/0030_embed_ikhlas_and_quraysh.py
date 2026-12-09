from django.db import migrations
from django.utils import timezone


VIDEOS = {
    "Ikhlas": ("Al-Ikhlas", "djbDOun6k78"),
    "Quraysh": ("Quraysh", "SuEAMZciTM0"),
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
    dependencies = [("catalog", "0029_embed_recitation_lessons")]
    operations = [migrations.RunPython(update_article, migrations.RunPython.noop)]
