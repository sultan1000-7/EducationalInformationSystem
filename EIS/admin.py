from django.contrib import admin
from .models import *

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'user__email', 'user__first_name', 'user__last_name', 'middle_name', 'role', 'date_of_birth')  # Отображение этих полей
    search_fields = ('user__username', 'middle_name')  # Поиск по имени пользователя и отчеству
    list_filter = ('role',)  # Фильтрация по роли

admin.site.register(Course)
admin.site.register(Category)


