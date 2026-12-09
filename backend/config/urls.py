import mimetypes
from pathlib import Path
from django.conf import settings
from django.contrib import admin
from django.http import FileResponse, Http404
from django.urls import path, include, re_path
from django.views.static import serve


def serve_frontend(request, path_tail=''):
    dist_dir = Path(settings.FRONTEND_DIST_DIR)
    if not dist_dir.exists():
        raise Http404('Frontend bundle not found.')

    cleaned = (path_tail or '').lstrip('/')
    candidate = (dist_dir / cleaned).resolve()
    try:
        candidate.relative_to(dist_dir.resolve())
    except ValueError:
        raise Http404('Invalid path.')

    if cleaned and candidate.is_file():
        content_type, _ = mimetypes.guess_type(str(candidate))
        return FileResponse(open(candidate, 'rb'), content_type=content_type or 'application/octet-stream')

    index_file = dist_dir / 'index.html'
    if index_file.is_file():
        return FileResponse(open(index_file, 'rb'), content_type='text/html; charset=utf-8')
    raise Http404('Frontend index.html not found.')


urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/auth/', include('matrimonial.auth_urls')),
    path('api/matrimonial/', include('matrimonial.urls')),
    path('api/ai/', include('ai_matchmaker.urls')),
    re_path(r'^media/(?P<path>.*)$', serve, {'document_root': settings.MEDIA_ROOT}),
]

if getattr(settings, 'SERVE_FRONTEND', False) and Path(settings.FRONTEND_DIST_DIR).exists():
    urlpatterns += [
        re_path(r'^(?!api/|admin/|media/|static/)(?P<path_tail>.*)$', serve_frontend),
    ]
