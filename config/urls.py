from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('apps.core.urls')),
    path('accounts/', include('apps.accounts.urls')),
    path('courses/', include('apps.courses.urls')),
    path('learning/', include('apps.learning.urls')),
    # Old bookmarks. Mutating AJAX endpoints are intentionally retired.
    path('main/', RedirectView.as_view(pattern_name='core:home')),
    path('register/', RedirectView.as_view(pattern_name='accounts:register')),
    path('profile/', RedirectView.as_view(pattern_name='accounts:profile')),
    path('main/courses/', RedirectView.as_view(pattern_name='courses:list')),
    path('main/courses/add/', RedirectView.as_view(pattern_name='courses:create')),
    path('main/courses/demo/', RedirectView.as_view(pattern_name='learning:demo')),
]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
