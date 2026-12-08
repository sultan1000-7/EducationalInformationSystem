from django.contrib import admin
from .models import UserProfile


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'middle_name', 'date_of_birth')
    search_fields = ('user__username', 'user__email', 'user__first_name', 'user__last_name', 'middle_name')
    list_filter = ('role',)
    readonly_fields = ('user',)
    list_select_related = ('user',)

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
