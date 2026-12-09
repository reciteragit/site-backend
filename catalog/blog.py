from django.core.paginator import Paginator
from django.db.models import BooleanField, Case, Value, When
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.views.decorators.http import require_safe
from markdown_it import MarkdownIt
import nh3

from .blog_models import BlogPost


def demote_title(state):
    for token in state.tokens:
        if token.tag == "h1":
            token.tag = "h2"


markdown = MarkdownIt("commonmark", {"html": False})
markdown.enable("table")
markdown.core.ruler.after("block", "single_article_title", demote_title)


def render_article(source):
    return nh3.clean(
        markdown.render(source),
        tags={"p", "h2", "h3", "h4", "h5", "h6", "a", "img", "ul", "ol", "li", "strong", "em",
              "blockquote", "pre", "code", "br", "hr", "table", "thead", "tbody", "tr", "th", "td"},
        attributes={"a": {"href", "title"}, "img": {"src", "alt", "title"}, "ol": {"start"}},
        url_schemes={"https", "http", "mailto"},
    )


def published_posts():
    return BlogPost.objects.filter(published=True, published_at__lte=timezone.now())


def public_posts():
    return published_posts().defer("cover").annotate(
        has_cover=Case(When(cover__isnull=False, then=Value(True)), default=Value(False), output_field=BooleanField()),
    )


def post_data(post):
    return {
        "title": post.title, "slug": post.slug, "excerpt": post.excerpt,
        "author": post.author, "language": post.language, "published_at": post.published_at.isoformat(),
        "updated_at": post.updated_at.isoformat(),
        "cover": {"alt": post.cover_alt, "width": post.cover_width, "height": post.cover_height} if post.has_cover else None,
    }


@require_safe
def blog_list(request):
    posts = Paginator(public_posts().defer("body"), 12)
    page = posts.get_page(request.GET.get("page"))
    return JsonResponse({"posts": [post_data(post) for post in page], "page": page.number, "pages": posts.num_pages})


@require_safe
def blog_detail(request, slug):
    post = get_object_or_404(public_posts(), slug=slug)
    data = post_data(post)
    data.update(html=render_article(post.body), seo_title=post.seo_title, seo_description=post.seo_description, noindex=post.noindex)
    return JsonResponse(data)


@require_safe
def blog_cover(request, slug):
    post = get_object_or_404(published_posts().only("cover"), slug=slug, cover__isnull=False)
    response = HttpResponse(bytes(post.cover), content_type="image/webp")
    response["Cache-Control"] = "public, max-age=300"
    response["X-Content-Type-Options"] = "nosniff"
    return response


@require_safe
def blog_sitemap(request):
    records = published_posts().filter(noindex=False).values("slug", "updated_at")
    return JsonResponse({"posts": list(records)})
