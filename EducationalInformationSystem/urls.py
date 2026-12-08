"""
URL configuration for EducationalInformationSystem project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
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
from django.views.generic import RedirectView
from django.conf.urls.static import static
from django.conf import settings
from django.contrib import admin
from django.urls import path

from EIS import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.redirect_to_main, name='redirect_to_main'),
    path('main/', views.main, name='main'),
    path('register/', views.register, name='register'),
    path('register/user', views.register_user, name='register_user'),
    path('ajax-login/', views.ajax_login, name='ajax_login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile, name='profile'),
    path('profile/update/', views.update_profile, name='update_profile'),
    path('profile/update-image/', views.update_profile_image, name='update_profile_image'),
    path('main/courses/', views.courses, name='courses'),
    path('main/courses/demo/', views.learning_demo, name='learning_demo'),
    path('main/courses/add/', views.add_course, name='add_course'),
    path('main/courses/add/category-autocomplete/', views.category_autocomplete, name='category_autocomplete'),
    path('main/courses/check-category/', views.check_category , name='check_category'),
    path('main/courses/add/create-course/', views.create_course, name='create_course'),
    path('favicon.ico', RedirectView.as_view(url='/static/favicon.ico')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
