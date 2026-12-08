from django.contrib import admin
from .models import Category, Course


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    search_fields = ('name',)


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('title', 'teacher', 'created_at')
    list_filter = ('categories', 'created_at')
    search_fields = ('title', 'description', 'teacher__user__username')
    filter_horizontal = ('categories',)
    list_select_related = ('teacher__user',)
