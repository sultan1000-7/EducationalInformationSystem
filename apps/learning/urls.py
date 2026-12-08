from django.urls import path
from . import views

app_name = 'learning'
urlpatterns = [path('demo/', views.demo, name='demo')]
