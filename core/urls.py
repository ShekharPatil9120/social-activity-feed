"""
URL configuration for core project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)
from django.conf import settings
from django.conf.urls.static import static
from django.views.static import serve as static_serve

from core.views import home, serve_frontend_html

from rest_framework import permissions
from drf_yasg.views import get_schema_view
from drf_yasg import openapi

schema_view = get_schema_view(
    openapi.Info(
        title="Social Activity Feed API",
        default_version='v1',
        description="API for social activity feed",
    ),
    public=True,
    permission_classes=(permissions.AllowAny,),
)

urlpatterns = [
    path("admin/", admin.site.urls),
    # Serve the frontend login page at site root
    path('', home, name='home'),
    # Serve other frontend html pages directly (register, feed, create-post, profile)
    path('register.html', lambda req: serve_frontend_html(req, 'register.html'), name='register'),
    path('login.html', lambda req: serve_frontend_html(req, 'login.html'), name='login_page'),
    path('feed.html', lambda req: serve_frontend_html(req, 'feed.html'), name='feed_page'),
    path('create-post.html', lambda req: serve_frontend_html(req, 'create-post.html'), name='create_post'),
    path('profile.html', lambda req: serve_frontend_html(req, 'profile.html'), name='profile_page'),
    # Profile pages
    path('user_profile.html', lambda req: serve_frontend_html(req, 'user_profile.html'), name='user_profile'),
    path('my_profile.html', lambda req: serve_frontend_html(req, 'my_profile.html'), name='my_profile'),
    path('update_profile.html', lambda req: serve_frontend_html(req, 'update_profile.html'), name='update_profile'),
    path('upload_picture.html', lambda req: serve_frontend_html(req, 'upload_picture.html'), name='upload_picture'),
    # API routes (router) are included after the site root so API endpoints remain reachable
    path('', include('feed.urls')),
    path('auth/login/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('auth/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('swagger(<format>\.json|\.yaml)', schema_view.without_ui(cache_timeout=0), name='schema-json'),
    path('swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    path('redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),
] + static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

# Serve uploaded media in DEBUG
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# During development serve frontend /js/ and /css/ directly from the frontend folder
if settings.DEBUG:
    urlpatterns += [
        path('js/<path:path>', static_serve, {'document_root': str(settings.FRONTEND_DIR / 'js')}),
        path('css/<path:path>', static_serve, {'document_root': str(settings.FRONTEND_DIR / 'css')}),
    ]
