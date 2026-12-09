from django.contrib import admin
from django.urls import include, path
from catalog.views import health
from catalog import blog
admin.site.site_header = "Recitera Administration"
admin.site.site_title = "Recitera Admin"
admin.site.index_title = "Overview"
admin.site.site_url = "https://www.recitera.com"
urlpatterns = [path("api/academy/", include("academy.urls")), path("admin/", admin.site.urls), path("api/health/", health), path("api/", include("catalog.urls"))]

urlpatterns += [
    path("api/blog/", blog.blog_list),
    path("api/blog/sitemap/", blog.blog_sitemap),
    path("api/blog/posts/<str:slug>/", blog.blog_detail),
    path("api/blog/posts/<str:slug>/cover/", blog.blog_cover),
]
