import os
from urllib.parse import parse_qs, urlparse

from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from django.db import models
from django.urls import reverse
from django.utils.text import slugify

MAX_IMAGE_BYTES = 4 * 1024 * 1024
IMAGE_EXTS = ["jpg", "jpeg", "png", "webp"]
UPLOAD_HELP = "Max ~4 MB (Vercel's upload limit is 4.5 MB). Compress screenshots to WebP first."


def validate_image_size(f):
    if f and getattr(f, "size", 0) > MAX_IMAGE_BYTES:
        raise ValidationError("Image is larger than 4 MB. Compress it (e.g. to WebP) and try again.")


image_validators = [FileExtensionValidator(IMAGE_EXTS), validate_image_size]


# ---------- URL helpers (embeds are built from URLs, never pasted HTML) ----------

def youtube_id(url):
    p = urlparse(url or "")
    host = (p.hostname or "").lower().removeprefix("www.").removeprefix("m.")
    if host == "youtu.be":
        return p.path.lstrip("/").split("/")[0] or None
    if host in ("youtube.com", "youtube-nocookie.com"):
        if p.path == "/watch":
            return parse_qs(p.query).get("v", [None])[0]
        parts = p.path.strip("/").split("/")
        if len(parts) >= 2 and parts[0] in ("embed", "shorts", "live"):
            return parts[1]
    return None


def video_embed_url(url):
    """YouTube → youtube-nocookie embed, Loom share → Loom embed, else None."""
    vid = youtube_id(url)
    if vid:
        return f"https://www.youtube-nocookie.com/embed/{vid}"
    p = urlparse(url or "")
    if (p.hostname or "").lower().removeprefix("www.") == "loom.com" and p.path.startswith("/share/"):
        return f"https://www.loom.com/embed/{p.path.split('/share/', 1)[1].strip('/')}"
    return None


def validate_video_url(url):
    if url and not video_embed_url(url):
        raise ValidationError("Use a YouTube video link (youtube.com / youtu.be) or a Loom share link (loom.com/share/...).")


POWERBI_PREFIX = "https://app.powerbi.com/view?r="


def validate_powerbi_url(url):
    if url and not url.startswith(POWERBI_PREFIX):
        raise ValidationError(f"Use a Power BI 'Publish to web' link starting with {POWERBI_PREFIX}")


class Ordered(models.Model):
    order = models.PositiveIntegerField(default=0)

    class Meta:
        abstract = True
        ordering = ["order"]


# ---------- Profile & social ----------

class SiteProfile(models.Model):
    full_name = models.CharField(max_length=120)
    headline = models.CharField(max_length=200)
    tagline = models.CharField(max_length=200, blank=True)
    short_intro = models.TextField(blank=True)
    bio = models.TextField(blank=True, help_text="Markdown allowed.")
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=30, blank=True, help_text="Shown as written, e.g. +90 542 795 33 57")
    show_whatsapp = models.BooleanField(default=True)
    location = models.CharField(max_length=120, blank=True)
    photo = models.ImageField(upload_to="profile/", blank=True, validators=image_validators, help_text=UPLOAD_HELP)
    cv_file = models.FileField(upload_to="cv/", blank=True, validators=[FileExtensionValidator(["pdf"])])
    meta_description = models.CharField(max_length=160, blank=True)
    show_ai_content = models.BooleanField(default=True)
    ai_content_title = models.CharField(max_length=120, default="AI content creation")
    ai_content_description = models.TextField(blank=True)
    ai_content_featured_video_url = models.URLField(blank=True, validators=[validate_video_url])

    class Meta:
        verbose_name = "Site profile"

    def __str__(self):
        return self.full_name

    def save(self, *args, **kwargs):
        self.pk = 1  # singleton
        super().save(*args, **kwargs)

    @classmethod
    def load(cls):
        return cls.objects.filter(pk=1).first()

    @property
    def phone_digits(self):
        return "".join(c for c in self.phone if c.isdigit())

    @property
    def ai_video_embed(self):
        return video_embed_url(self.ai_content_featured_video_url)


PLATFORM_HOSTS = {
    "linkedin": ["linkedin.com"],
    "github": ["github.com"],
    "instagram": ["instagram.com"],
    "youtube": ["youtube.com", "youtu.be"],
    "x": ["x.com", "twitter.com"],
    "tiktok": ["tiktok.com"],
    "facebook": ["facebook.com", "fb.com"],
    "medium": ["medium.com"],
    "kaggle": ["kaggle.com"],
    "upwork": ["upwork.com"],
    "bionluk": ["bionluk.com"],
}


class SocialLink(Ordered):
    PLATFORM_CHOICES = [
        ("linkedin", "LinkedIn"), ("github", "GitHub"), ("instagram", "Instagram"), ("youtube", "YouTube"),
        ("x", "X"), ("tiktok", "TikTok"), ("facebook", "Facebook"), ("medium", "Medium"),
        ("kaggle", "Kaggle"), ("upwork", "Upwork"), ("bionluk", "Bionluk"), ("website", "Website"),
        ("other", "Other"),
    ]
    GROUP_CHOICES = [("personal", "Personal"), ("ai_content", "AI content")]

    profile = models.ForeignKey(SiteProfile, on_delete=models.CASCADE, related_name="social_links")
    platform = models.CharField(max_length=20, choices=PLATFORM_CHOICES)
    group = models.CharField(max_length=20, choices=GROUP_CHOICES, default="personal")
    url = models.URLField()
    handle = models.CharField(max_length=80, blank=True, help_text="e.g. @alpersancili")
    label = models.CharField(max_length=80, blank=True, help_text="Overrides the display text")
    show_in_footer = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["group", "order"]

    def __str__(self):
        return f"{self.get_group_display()} · {self.get_platform_display()}"

    @property
    def display(self):
        return self.label or self.handle or self.get_platform_display()

    def clean(self):
        p = urlparse(self.url or "")
        if p.scheme != "https":
            raise ValidationError({"url": "Use an https:// link."})
        hosts = PLATFORM_HOSTS.get(self.platform)
        if hosts:
            host = (p.hostname or "").lower()
            if not any(host == h or host.endswith("." + h) for h in hosts):
                raise ValidationError({"url": f"A {self.get_platform_display()} link must be on {' or '.join(hosts)}."})


# ---------- Projects ----------

class Category(Ordered):
    name = models.CharField(max_length=60)
    slug = models.SlugField(unique=True)

    class Meta(Ordered.Meta):
        verbose_name_plural = "categories"

    def __str__(self):
        return self.name


class Tool(models.Model):
    name = models.CharField(max_length=60)
    slug = models.SlugField(unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class PublishedQuerySet(models.QuerySet):
    def published(self):
        return self.filter(is_published=True)


class Project(Ordered):
    title = models.CharField(max_length=150)
    slug = models.SlugField(unique=True, blank=True)
    summary = models.CharField(max_length=200, help_text="One line, shown on the card.")
    overview = models.TextField(blank=True, help_text="Markdown allowed.")
    problem = models.TextField(blank=True, help_text="Markdown allowed.")
    approach = models.TextField(blank=True, help_text="Markdown allowed.")
    results = models.TextField(blank=True, help_text="Markdown allowed.")
    cover_image = models.ImageField(upload_to="projects/covers/", blank=True, validators=image_validators, help_text=UPLOAD_HELP)
    categories = models.ManyToManyField(Category, blank=True, related_name="projects")
    tools = models.ManyToManyField(Tool, blank=True, related_name="projects")
    date = models.DateField()
    live_url = models.URLField(blank=True)
    github_url = models.URLField(blank=True)
    app_store_url = models.URLField(blank=True)
    play_store_url = models.URLField(blank=True)
    powerbi_embed_url = models.URLField(blank=True, max_length=500, validators=[validate_powerbi_url],
                                        help_text="Power BI → File → Embed report → Publish to web. The report becomes public.")
    video_url = models.URLField(blank=True, validators=[validate_video_url], help_text="YouTube or Loom link.")
    is_featured = models.BooleanField(default=False)
    is_published = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = PublishedQuerySet.as_manager()

    class Meta:
        ordering = ["order", "-date"]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title)[:45] or "project"
            slug, i = base, 2
            while Project.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug, i = f"{base}-{i}", i + 1
            self.slug = slug
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("portfolio:project_detail", args=[self.slug])

    @property
    def video_embed(self):
        return video_embed_url(self.video_url)


class ProjectImage(Ordered):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField(upload_to="projects/gallery/", validators=image_validators, help_text=UPLOAD_HELP)
    caption = models.CharField(max_length=200, blank=True)

    def __str__(self):
        return self.caption or f"Image {self.pk}"


# Only document/data types. Blocks .html/.svg/.js etc., which a browser could run from the public bucket.
DOWNLOAD_EXTS = ["pdf", "xlsx", "xlsm", "xls", "csv", "sql", "txt", "docx", "pptx", "pbix", "zip", "json", "ipynb"]


class ProjectFile(Ordered):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="files")
    file = models.FileField(upload_to="projects/files/", blank=True, validators=[FileExtensionValidator(DOWNLOAD_EXTS)],
                            help_text="Files under 4 MB. For bigger files upload in Supabase and paste the URL below.")
    external_url = models.URLField(blank=True, max_length=500)
    label = models.CharField(max_length=120)

    def __str__(self):
        return self.label

    def clean(self):
        if bool(self.file) == bool(self.external_url):
            raise ValidationError("Provide either a file or an external URL (exactly one).")

    @property
    def href(self):
        return self.file.url if self.file else self.external_url

    @property
    def extension(self):
        name = self.file.name if self.file else urlparse(self.external_url).path
        return os.path.splitext(name)[1].lstrip(".").upper() or "FILE"

    @property
    def size(self):
        if not self.file:
            return None
        try:
            return self.file.size
        except Exception:
            return None


# ---------- About ----------

class Experience(Ordered):
    role = models.CharField(max_length=150)
    organisation = models.CharField(max_length=150)
    location = models.CharField(max_length=120, blank=True)
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True, help_text="Leave empty for 'Present'.")
    bullets = models.TextField(blank=True, help_text="One bullet per line.")

    def __str__(self):
        return f"{self.role} — {self.organisation}"

    @property
    def bullet_list(self):
        return [b.strip() for b in self.bullets.splitlines() if b.strip()]


class Education(Ordered):
    degree = models.CharField(max_length=150)
    school = models.CharField(max_length=150)
    start_year = models.CharField(max_length=20)
    end_year = models.CharField(max_length=20, blank=True)
    note = models.TextField(blank=True)

    class Meta(Ordered.Meta):
        verbose_name_plural = "education"

    def __str__(self):
        return self.degree


class Certification(Ordered):
    name = models.CharField(max_length=150)
    issuer = models.CharField(max_length=120)
    year = models.PositiveIntegerField()
    url = models.URLField(blank=True)

    def __str__(self):
        return self.name


class Language(Ordered):
    name = models.CharField(max_length=60)
    level = models.CharField(max_length=120)

    def __str__(self):
        return self.name


class SkillGroup(Ordered):
    title = models.CharField(max_length=80)
    items = models.TextField(help_text="Comma-separated.")

    def __str__(self):
        return self.title

    @property
    def item_list(self):
        return [i.strip() for i in self.items.split(",") if i.strip()]
