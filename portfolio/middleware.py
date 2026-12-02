CSP = (
    "default-src 'self'; "
    "img-src 'self' data: https:; "
    "style-src 'self'; "
    "script-src 'self'; "
    "font-src 'self'; "
    "frame-src https://app.powerbi.com https://www.youtube-nocookie.com https://www.loom.com; "
    "frame-ancestors 'none'; base-uri 'self'; form-action 'self'"
)


class ContentSecurityPolicyMiddleware:
    """Adds a CSP to public pages. The admin is skipped (it uses inline scripts)."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        from django.conf import settings

        response = self.get_response(request)
        if not request.path.startswith("/" + settings.ADMIN_URL):
            response.setdefault("Content-Security-Policy", CSP)
            response.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=(), payment=(), usb=()")
        return response
