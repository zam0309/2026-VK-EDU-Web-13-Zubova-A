from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.staticfiles.views import serve
from django.http import HttpResponse
from django.template.loader import render_to_string
from django.urls import include, path


def bench(request):
    return HttpResponse(render_to_string('core/sample.html', {'title': 'AskPupkin'}))


urlpatterns = [
    path('sample.html', serve, {'path': 'sample.html', 'insecure': True}),
    path('bench/', bench),
    path('admin/', admin.site.urls),
    path('', include('core.urls')),
    path('', include('questions.urls')),
]

if settings.DEBUG:
    from debug_toolbar.toolbar import debug_toolbar_urls

    urlpatterns += debug_toolbar_urls()
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
