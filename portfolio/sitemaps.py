from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from .models import Project


class StaticSitemap(Sitemap):
    def items(self):
        return ["portfolio:home", "portfolio:projects", "portfolio:about"]

    def location(self, item):
        return reverse(item)


class ProjectSitemap(Sitemap):
    def items(self):
        return Project.objects.published()

    def lastmod(self, obj):
        return obj.updated_at


sitemaps = {"static": StaticSitemap, "projects": ProjectSitemap}
