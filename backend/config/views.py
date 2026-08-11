import mimetypes
from pathlib import Path

from django.conf import settings
from django.http import FileResponse, Http404, HttpResponseRedirect

FRONTEND_DIR = Path(settings.BASE_DIR).parent / "frontend"


def serve_frontend(request, path=""):
    if not path:
        path = "login.html"
    target = (FRONTEND_DIR / path).resolve()
    if FRONTEND_DIR.resolve() not in target.parents or not target.is_file():
        raise Http404
    content_type = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
    return FileResponse(open(target, "rb"), content_type=content_type)
