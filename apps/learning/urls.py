from django.urls import path
from . import views

app_name = 'learning'
urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('demo/', views.demo, name='demo'),
    path('courses/<int:course_id>/enroll/', views.enroll, name='enroll'),
    path('courses/<int:course_id>/', views.course, name='course'),
    path('courses/<int:course_id>/<slug:slug>/', views.lesson, name='lesson'),
    path('courses/<int:course_id>/<slug:slug>/test/', views.begin_test, name='begin_test'),
    path('attempts/<int:attempt_id>/', views.test, name='test'),
    path('attempts/<int:attempt_id>/result/', views.result, name='result'),
]
