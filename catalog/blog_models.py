from django.db import models
from django.utils import timezone


class BlogPost(models.Model):
    title = models.CharField(max_length=180)
    slug = models.SlugField(max_length=160, unique=True, allow_unicode=True)
    excerpt = models.CharField(max_length=300, help_text="Summary shown on the blog and used as the default search description.")
    body = models.TextField()
    author = models.CharField(max_length=120, default="Recitera")
    language = models.CharField(max_length=8, choices=[("en", "English"), ("fa", "Persian"), ("ar", "Arabic")], default="en")
    seo_title = models.CharField(max_length=70, blank=True, help_text="Optional search title. Aim for 50–60 characters.")
    seo_description = models.CharField(max_length=160, blank=True, help_text="Optional search description. Aim for 120–160 characters.")
    cover = models.BinaryField(null=True, editable=False)
    cover_alt = models.CharField(max_length=180, blank=True)
    cover_width = models.PositiveSmallIntegerField(null=True, editable=False)
    cover_height = models.PositiveSmallIntegerField(null=True, editable=False)
    published = models.BooleanField(default=False, help_text="Leave unchecked to save a private draft.")
    published_at = models.DateTimeField(null=True, blank=True, help_text="Leave blank to publish now, or choose a future date.")
    noindex = models.BooleanField(default=False, verbose_name="Hide from search engines")
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-published_at", "-pk"]
        indexes = [models.Index(fields=["published", "published_at"])]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if self.published and not self.published_at:
            self.published_at = timezone.now()
            if kwargs.get("update_fields") is not None:
                kwargs["update_fields"] = {*kwargs["update_fields"], "published_at"}
        super().save(*args, **kwargs)
