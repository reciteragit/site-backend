from io import BytesIO

from django import forms
from django.contrib import admin
from django.utils import timezone
from django.utils.html import format_html
from django.utils.text import slugify
from PIL import Image, ImageOps, UnidentifiedImageError
from unfold.admin import ModelAdmin

from .blog_models import BlogPost


class MarkdownWidget(forms.Textarea):
    def __init__(self):
        super().__init__(attrs={"data-blog-markdown": "true", "rows": 14})

    class Media:
        css = {"all": ("recitera/blog/easymde.min.css", "recitera/blog/editor.css")}
        js = ("recitera/blog/easymde.min.js", "recitera/blog/purify.min.js", "recitera/blog/editor.js")


class BlogPostForm(forms.ModelForm):
    slug = forms.SlugField(max_length=160, allow_unicode=True, required=False, help_text="Leave blank to create it from the title. Do not change published addresses.")
    cover_upload = forms.FileField(required=False, help_text="JPEG, PNG or WebP, up to 3 MB. A wide image works best for sharing.")
    remove_cover = forms.BooleanField(required=False)

    class Meta:
        model = BlogPost
        fields = "__all__"
        widgets = {"body": MarkdownWidget()}

    def clean_cover_upload(self):
        image = self.cleaned_data.get("cover_upload")
        if not image:
            return image
        if image.size > 3 * 1024 * 1024:
            raise forms.ValidationError("Upload an image no larger than 3 MB.")
        try:
            with Image.open(image) as original:
                if original.format not in {"JPEG", "PNG", "WEBP"} or original.width * original.height > 16_000_000 or getattr(original, "n_frames", 1) != 1:
                    raise forms.ValidationError("Choose a still JPEG, PNG or WebP image up to 16 megapixels.")
                cover = ImageOps.exif_transpose(original)
                cover.thumbnail((1600, 1200))
                rgba = cover.convert("RGBA")
                background = Image.new("RGB", rgba.size, "white")
                background.paste(rgba, mask=rgba.getchannel("A"))
                data = BytesIO()
                background.save(data, format="WEBP", quality=86)
                return data.getvalue(), *background.size
        except (UnidentifiedImageError, OSError, Image.DecompressionBombError) as error:
            raise forms.ValidationError("Upload a valid JPEG, PNG or WebP image.") from error

    def clean(self):
        cleaned = super().clean()
        if "slug" in self.fields and not cleaned.get("slug") and cleaned.get("title"):
            cleaned["slug"] = slugify(cleaned["title"], allow_unicode=True)[:160].rstrip("-_")
            if not cleaned["slug"]:
                self.add_error("slug", "Enter an article URL slug.")
        upload = cleaned.get("cover_upload")
        remove = cleaned.get("remove_cover")
        if upload and remove:
            self.add_error("remove_cover", "Choose either a replacement or removal.")
        if (upload or self.instance.cover and not remove) and not cleaned.get("cover_alt"):
            self.add_error("cover_alt", "Describe the cover image for readers who cannot see it.")
        return cleaned

    def save(self, commit=True):
        post = super().save(commit=False)
        upload = self.cleaned_data.get("cover_upload")
        if upload:
            post.cover, post.cover_width, post.cover_height = upload
        elif self.cleaned_data.get("remove_cover"):
            post.cover = post.cover_width = post.cover_height = None
            post.cover_alt = ""
        if commit:
            post.save()
        return post


@admin.register(BlogPost)
class BlogPostAdmin(ModelAdmin):
    form = BlogPostForm
    list_display = ("title", "author", "publication_status", "published_at", "noindex")
    list_filter = ("published", "noindex", "language")
    search_fields = ("title", "slug", "excerpt", "author")
    readonly_fields = ("updated_at", "public_link", "current_cover")
    fieldsets = (
        ("Article", {"fields": ("title", "slug", "author", "language", "excerpt", "body")}),
        ("Cover image", {"fields": ("current_cover", "cover_upload", "cover_alt", "remove_cover")}),
        ("Search and social", {"fields": ("seo_title", "seo_description", "noindex")}),
        ("Publication", {"fields": ("published", "published_at", "updated_at", "public_link")}),
    )

    def get_readonly_fields(self, request, obj=None):
        return (*self.readonly_fields, "slug") if obj and obj.published_at and obj.published_at <= timezone.now() else self.readonly_fields

    @admin.display(description="Status")
    def publication_status(self, post):
        if not post.published:
            return "Draft"
        return "Published" if post.published_at and post.published_at <= timezone.now() else "Scheduled"

    @admin.display(description="Public article")
    def public_link(self, post):
        if post and self.publication_status(post) == "Published":
            return format_html('<a href="https://www.recitera.com/blog/{}">Open published article</a>', post.slug)
        return "Available after publication."

    @admin.display(description="Current cover")
    def current_cover(self, post):
        if post and post.cover_width:
            return f"{post.cover_width} × {post.cover_height} pixels"
        return "No image uploaded."
