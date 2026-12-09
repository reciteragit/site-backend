from datetime import timedelta
from io import BytesIO

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from PIL import Image

from .blog_models import BlogPost


class BlogTests(TestCase):
    def setUp(self):
        admin = get_user_model().objects.create_superuser(username="blog-admin", password="blog-test-only")
        self.client.force_login(admin)

    def test_create_article_in_admin_and_render_publicly(self):
        image = BytesIO()
        Image.new("RGB", (240, 160), "white").save(image, format="PNG")
        add = reverse("admin:catalog_blogpost_add")
        self.assertContains(self.client.get(add), "/static/recitera/blog/easymde.min.")
        response = self.client.post(add, {
            "title": "Learning Recitation", "author": "Recitera", "language": "en",
            "excerpt": "A teaching article", "body": "# First heading\n\n**Read** [this](https://www.recitera.com)\n\n<script>alert(1)</script>",
            "seo_title": "Learning Recitation", "seo_description": "Tips for learners",
            "cover_upload": SimpleUploadedFile("cover.png", image.getvalue(), "image/png"),
            "cover_alt": "Sample cover", "published": "on", "_save": "Save",
        })
        self.assertEqual(response.status_code, 302)
        post = BlogPost.objects.get(slug="learning-recitation")
        self.assertIsNotNone(post.published_at)
        article = self.client.get("/api/blog/posts/learning-recitation/").json()
        self.assertIn("<h2>First heading</h2>", article["html"])
        self.assertIn("<strong>Read</strong>", article["html"])
        self.assertNotIn("<script>", article["html"])
        self.assertEqual(article["seo_description"], "Tips for learners")
        self.assertEqual(article["cover"], {"width": 240, "height": 160, "alt": "Sample cover"})
        self.assertEqual(self.client.get("/api/blog/posts/learning-recitation/cover/")["Content-Type"], "image/webp")
        self.assertIn(post.slug, {item["slug"] for item in self.client.get("/api/blog/sitemap/").json()["posts"]})

    def test_drafts_future_and_noindex_stay_out_of_sitemap(self):
        for slug, fields in [
            ("draft", {}),
            ("scheduled", {"published": True, "published_at": timezone.now() + timedelta(days=1)}),
            ("unindexed", {"published": True, "noindex": True}),
        ]:
            BlogPost.objects.create(title=slug, slug=slug, excerpt="Summary", body="Text", **fields)
        self.assertTrue({"draft", "scheduled", "unindexed"}.isdisjoint(
            item["slug"] for item in self.client.get("/api/blog/sitemap/").json()["posts"]
        ))
        slugs = {p["slug"] for p in self.client.get("/api/blog/").json()["posts"]}
        self.assertIn("unindexed", slugs)
        self.assertTrue({"draft", "scheduled"}.isdisjoint(slugs))
        for slug in ("draft", "scheduled"):
            self.assertEqual(self.client.get(f"/api/blog/posts/{slug}/").status_code, 404)
            self.assertEqual(self.client.get(f"/api/blog/posts/{slug}/cover/").status_code, 404)
        self.assertTrue(self.client.get("/api/blog/posts/unindexed/").json()["noindex"])
