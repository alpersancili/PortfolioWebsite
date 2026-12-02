import json

from django.utils.safestring import mark_safe

from .models import SiteProfile


def site(request):
    profile = SiteProfile.load()
    links = list(profile.social_links.filter(is_active=True)) if profile else []
    ctx = {
        "profile": profile,
        "personal_links": [x for x in links if x.group == "personal" and x.show_in_footer],
        "ai_links": [x for x in links if x.group == "ai_content"],
        "canonical_url": request.build_absolute_uri(request.path),
    }
    if profile:
        ld = {
            "@context": "https://schema.org", "@type": "Person",
            "name": profile.full_name, "jobTitle": profile.headline,
            "url": request.build_absolute_uri("/"),
            "sameAs": [x.url for x in links],
        }
        if profile.email:
            ld["email"] = f"mailto:{profile.email}"
        # Escape "<" so the JSON can't close the <script> tag.
        ctx["person_ld"] = mark_safe(json.dumps(ld, ensure_ascii=False).replace("<", "\\u003c"))
    return ctx
