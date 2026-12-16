from django.conf import settings
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, render

from . import models as m

HIGHLIGHT_SLUGS = [
    "supermarket-sql-analysis", "excel-production-planner", "sales-forecast-backtest", "data-quality-audit",
]


def _projects():
    return m.Project.objects.published().prefetch_related("categories", "tools")


def home(request):
    return render(request, "home.html", {
        "featured": _projects().filter(is_featured=True)[:6],
        "categories": m.Category.objects.all(),
        "highlight_projects": sorted(_projects().filter(slug__in=HIGHLIGHT_SLUGS), key=lambda p: HIGHLIGHT_SLUGS.index(p.slug)),
        "experiences": m.Experience.objects.exclude(role__icontains="Erasmus")[:2],
        "languages": m.Language.objects.all(),
        "skill_groups": m.SkillGroup.objects.all(),
    })


def project_list(request):
    categories = m.Category.objects.all()
    active = None
    projects = _projects()
    slug = request.GET.get("category")
    if slug:
        active = categories.filter(slug=slug).first()
        projects = projects.filter(categories=active) if active else projects.none()
    return render(request, "projects/list.html", {
        "projects": projects, "categories": categories, "active": active, "bad_filter": bool(slug and not active),
    })


def project_detail(request, slug):
    project = get_object_or_404(_projects().prefetch_related("images", "files"), slug=slug)
    ordered = list(_projects().values_list("slug", "title"))
    idx = next(i for i, (s, _) in enumerate(ordered) if s == slug)
    prev = ordered[idx - 1] if idx > 0 else None
    nxt = ordered[idx + 1] if idx < len(ordered) - 1 else None
    return render(request, "projects/detail.html", {"project": project, "prev": prev, "next": nxt})


def about(request):
    return render(request, "about.html", {
        "experiences": m.Experience.objects.all(),
        "education": m.Education.objects.all(),
        "certifications": m.Certification.objects.all(),
        "languages": m.Language.objects.all(),
        "skill_groups": m.SkillGroup.objects.all(),
    })


def robots_txt(request):
    lines = ["User-agent: *", f"Disallow: /{settings.ADMIN_URL}",
             f"Sitemap: {request.build_absolute_uri('/sitemap.xml')}"]
    return HttpResponse("\n".join(lines) + "\n", content_type="text/plain")
