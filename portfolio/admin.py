from django.contrib import admin
from django.utils.html import format_html

from . import models as m


def thumb(image, size=60):
    if not image:
        return "—"
    return format_html('<img src="{}" style="height:{}px;border-radius:4px">', image.url, size)


class SocialLinkInline(admin.TabularInline):
    model = m.SocialLink
    extra = 0
    fields = ["group", "platform", "url", "handle", "label", "show_in_footer", "is_active", "order"]


@admin.register(m.SiteProfile)
class SiteProfileAdmin(admin.ModelAdmin):
    inlines = [SocialLinkInline]
    fieldsets = [
        ("Identity", {"fields": ["full_name", "headline", "tagline", "short_intro", "bio", "photo", "cv_file"]}),
        ("Contact", {"fields": ["email", "phone", "show_whatsapp", "location"]}),
        ("AI content section", {"fields": ["show_ai_content", "ai_content_title", "ai_content_description",
                                           "ai_content_featured_video_url"]}),
        ("SEO", {"fields": ["meta_description"]}),
    ]

    def has_add_permission(self, request):
        return not m.SiteProfile.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False


class ProjectImageInline(admin.TabularInline):
    model = m.ProjectImage
    extra = 1
    fields = ["image", "preview", "caption", "order"]
    readonly_fields = ["preview"]

    @admin.display(description="Preview")
    def preview(self, obj):
        return thumb(obj.image)


class ProjectFileInline(admin.TabularInline):
    model = m.ProjectFile
    extra = 1
    fields = ["label", "file", "external_url", "order"]


@admin.register(m.Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ["cover", "title", "date", "is_published", "is_featured", "order"]
    list_display_links = ["cover", "title"]
    list_editable = ["is_published", "is_featured", "order"]
    list_filter = ["categories", "is_published", "is_featured"]
    search_fields = ["title", "summary"]
    prepopulated_fields = {"slug": ("title",)}
    filter_horizontal = ["categories", "tools"]
    readonly_fields = ["cover_preview"]
    inlines = [ProjectImageInline, ProjectFileInline]
    fieldsets = [
        (None, {"fields": ["title", "slug", "summary", "date", "categories", "tools",
                           "cover_image", "cover_preview", "is_published", "is_featured", "order"]}),
        ("Story", {"fields": ["overview", "problem", "approach", "results"]}),
        ("Links", {"fields": ["live_url", "github_url", "app_store_url", "play_store_url"]}),
        ("Embeds", {"fields": ["powerbi_embed_url", "video_url"]}),
    ]

    @admin.display(description="")
    def cover(self, obj):
        return thumb(obj.cover_image, 40)

    @admin.display(description="Current cover")
    def cover_preview(self, obj):
        return thumb(obj.cover_image, 160)


@admin.register(m.Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ["name", "slug", "order"]
    list_editable = ["order"]
    prepopulated_fields = {"slug": ("name",)}


@admin.register(m.Tool)
class ToolAdmin(admin.ModelAdmin):
    search_fields = ["name"]
    prepopulated_fields = {"slug": ("name",)}


@admin.register(m.Experience)
class ExperienceAdmin(admin.ModelAdmin):
    list_display = ["role", "organisation", "start_date", "end_date", "order"]
    list_editable = ["order"]


for model, cols in [
    (m.Education, ["degree", "school", "start_year", "end_year", "order"]),
    (m.Certification, ["name", "issuer", "year", "order"]),
    (m.Language, ["name", "level", "order"]),
    (m.SkillGroup, ["title", "items", "order"]),
]:
    admin.site.register(model, type(f"{model.__name__}Admin", (admin.ModelAdmin,),
                                    {"list_display": cols, "list_editable": ["order"]}))
