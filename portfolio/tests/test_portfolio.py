from datetime import date

import pytest
from django.core.exceptions import ValidationError
from django.core.management import call_command

from portfolio import models as m

pytestmark = pytest.mark.django_db


@pytest.fixture
def profile():
    return m.SiteProfile.objects.create(full_name="Alper Sancılı", headline="Industrial Engineer",
                                        ai_content_description="AI videos")


def make_project(**kw):
    defaults = {"title": "Test project", "summary": "s", "date": date(2026, 1, 1), "is_published": True}
    defaults.update(kw)
    return m.Project.objects.create(**defaults)


# --- embed URL validation ---

@pytest.mark.parametrize("url,expected", [
    ("https://www.youtube.com/watch?v=abc123", "https://www.youtube-nocookie.com/embed/abc123"),
    ("https://youtu.be/abc123", "https://www.youtube-nocookie.com/embed/abc123"),
    ("https://www.youtube.com/shorts/abc123", "https://www.youtube-nocookie.com/embed/abc123"),
    ("https://www.loom.com/share/xyz", "https://www.loom.com/embed/xyz"),
    ("https://vimeo.com/1", None),
])
def test_video_embed_url(url, expected):
    assert m.video_embed_url(url) == expected


def test_bad_video_url_rejected():
    with pytest.raises(ValidationError):
        m.validate_video_url("https://evil.example.com/watch?v=1")


def test_powerbi_url_validation():
    m.validate_powerbi_url("https://app.powerbi.com/view?r=abc")
    with pytest.raises(ValidationError):
        m.validate_powerbi_url("https://example.com/view?r=abc")


# --- social links ---

@pytest.mark.parametrize("platform,url,ok", [
    ("instagram", "https://www.instagram.com/alper", True),
    ("instagram", "https://youtube.com/@alper", False),
    ("youtube", "https://youtu.be/x", True),
    ("linkedin", "https://evil-linkedin.com/in/x", False),
    ("upwork", "https://www.upwork.com/freelancers/~0166dc8cb18e909036", True),
    ("upwork", "https://upwork.evil.com/x", False),
    ("bionluk", "https://bionluk.com/alpersancili", True),
    ("bionluk", "https://notbionluk.com/x", False),
    ("website", "https://alper.dev", True),
    ("website", "http://alper.dev", False),
])
def test_social_url_host_matches_platform(profile, platform, url, ok):
    link = m.SocialLink(profile=profile, platform=platform, url=url)
    if ok:
        link.clean()
    else:
        with pytest.raises(ValidationError):
            link.clean()


def test_inactive_social_link_hidden(client, profile):
    m.SocialLink.objects.create(profile=profile, platform="github", url="https://github.com/visible-user")
    m.SocialLink.objects.create(profile=profile, platform="kaggle", url="https://kaggle.com/hidden-user",
                                is_active=False)
    html = client.get("/").content.decode()
    assert "visible-user" in html
    assert "hidden-user" not in html


def test_ai_content_section_toggle(client, profile):
    assert "AI videos" in client.get("/").content.decode()
    profile.show_ai_content = False
    profile.save()
    assert "AI videos" not in client.get("/").content.decode()


def test_profile_is_singleton(profile):
    m.SiteProfile(full_name="Other", headline="x").save()
    assert m.SiteProfile.objects.count() == 1


def test_project_file_needs_exactly_one_source():
    p = make_project()
    with pytest.raises(ValidationError):
        m.ProjectFile(project=p, label="x").clean()
    m.ProjectFile(project=p, label="x", external_url="https://example.com/a.xlsx").clean()


# --- visibility & pages ---

def test_unpublished_project_hidden(client):
    make_project(title="Draft one", is_published=False)
    make_project(title="Public one", is_featured=True)
    assert "Draft one" not in client.get("/projects/").content.decode()
    assert "Public one" in client.get("/").content.decode()
    assert client.get("/projects/draft-one/").status_code == 404
    assert client.get("/projects/public-one/").status_code == 200


def test_category_filter_and_empty_state(client):
    cat = m.Category.objects.create(name="Power BI", slug="power-bi")
    m.Category.objects.create(name="SQL", slug="sql")
    make_project(title="Dash").categories.add(cat)
    assert "Dash" in client.get("/projects/?category=power-bi").content.decode()
    resp = client.get("/projects/?category=sql").content.decode()
    assert "Dash" not in resp and "coming soon" in resp


def test_detail_renders_embeds_and_sanitises_markdown(client):
    make_project(title="Embed", video_url="https://youtu.be/abc",
                 powerbi_embed_url="https://app.powerbi.com/view?r=xyz",
                 overview="**bold** <script>alert(1)</script>")
    html = client.get("/projects/embed/").content.decode()
    assert "youtube-nocookie.com/embed/abc" in html
    assert "app.powerbi.com/view?r=xyz" in html
    assert "<strong>bold</strong>" in html
    assert "<script>alert" not in html


@pytest.mark.parametrize("url,code", [("/", 200), ("/projects/", 200), ("/about/", 200),
                                      ("/robots.txt", 200), ("/does-not-exist/", 404)])
def test_status_codes(client, url, code):
    assert client.get(url).status_code == code


def test_sitemap_lists_published_only(client):
    make_project(title="Visible")
    make_project(title="Hidden", is_published=False)
    xml = client.get("/sitemap.xml").content.decode()
    assert "/projects/visible/" in xml and "/projects/hidden/" not in xml and "/about/" in xml


def test_robots_disallows_admin(client, settings):
    assert f"Disallow: /{settings.ADMIN_URL}" in client.get("/robots.txt").content.decode()


def test_csp_header_on_public_pages(client):
    assert "frame-src" in client.get("/")["Content-Security-Policy"]


# --- seed ---

def test_seed_is_idempotent():
    call_command("seed_portfolio")
    counts = [m.Project.objects.count(), m.Category.objects.count(), m.SocialLink.objects.count(),
              m.Experience.objects.count(), m.Tool.objects.count()]
    call_command("seed_portfolio")
    assert counts == [m.Project.objects.count(), m.Category.objects.count(), m.SocialLink.objects.count(),
                      m.Experience.objects.count(), m.Tool.objects.count()]
    assert counts[0] == 18 and counts[1] == 7
    assert not m.SocialLink.objects.filter(url="TODO").exists()


def test_download_rejects_executable_types():
    from django.core.files.uploadedfile import SimpleUploadedFile
    p = make_project()
    bad = m.ProjectFile(project=p, label="x", file=SimpleUploadedFile("evil.html", b"<script>"))
    with pytest.raises(ValidationError):
        bad.full_clean()
    ok = m.ProjectFile(project=p, label="x", file=SimpleUploadedFile("model.xlsx", b"data"))
    ok.full_clean()


def test_security_headers(client):
    r = client.get("/")
    assert r["X-Frame-Options"] == "DENY"
    assert "camera=()" in r["Permissions-Policy"]
    assert r["X-Content-Type-Options"] == "nosniff"


def test_no_inline_scripts_in_public_pages(client, profile):
    import re
    html = client.get("/").content.decode()
    inline = [s for s in re.findall(r"<script(?![^>]*\bsrc=)[^>]*>", html) if "ld+json" not in s]
    assert inline == []
