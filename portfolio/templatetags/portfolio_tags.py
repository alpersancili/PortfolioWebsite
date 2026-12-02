import bleach
import markdown as md
from django import template
from django.template.defaultfilters import filesizeformat
from django.utils.safestring import mark_safe

register = template.Library()

TAGS = ["p", "br", "strong", "em", "a", "ul", "ol", "li", "code", "pre", "blockquote", "h3", "h4", "hr"]


@register.filter
def markdownify(text):
    html = md.markdown(text or "", extensions=["extra", "sane_lists"])
    clean = bleach.clean(html, tags=TAGS, attributes={"a": ["href", "title"]}, protocols=["http", "https", "mailto"])
    return mark_safe(bleach.linkify(clean))


@register.filter
def size(value):
    return filesizeformat(value) if value else ""


@register.inclusion_tag("partials/icon.html")
def icon(name, cls="h-5 w-5"):
    return {"name": name, "cls": cls}
