from django.contrib import admin
from django.core.exceptions import ValidationError
from django.forms.models import BaseInlineFormSet
from .models import AnswerOption, Attempt, AttemptAnswer, Enrollment, Question, Topic


@admin.register(Topic)
class TopicAdmin(admin.ModelAdmin):
    list_display = ['title', 'course', 'position', 'is_published']
    list_filter = ['course', 'is_published']
    search_fields = ['title']


class OptionFormSet(BaseInlineFormSet):
    def clean(self):
        super().clean()
        if any(self.errors):
            return
        options = [form.cleaned_data for form in self.forms if form.cleaned_data and not form.cleaned_data.get('DELETE')]
        if len(options) < 2 or sum(bool(option.get('is_correct')) for option in options) != 1:
            raise ValidationError('Нужно не менее двух вариантов и ровно один правильный ответ.')


class OptionInline(admin.TabularInline):
    model = AnswerOption
    formset = OptionFormSet
    extra = 4


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ['prompt', 'topic', 'key']
    list_filter = ['topic__course', 'topic']
    inlines = [OptionInline]


class ReadOnlyAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Enrollment)
class EnrollmentAdmin(ReadOnlyAdmin):
    list_display = ['student', 'course', 'enrolled_at']
    list_filter = ['course']


class AttemptAnswerInline(admin.TabularInline):
    model = AttemptAnswer
    fields = ['position', 'prompt', 'selected_index', 'is_correct']
    readonly_fields = fields
    extra = 0
    can_delete = False

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Attempt)
class AttemptAdmin(ReadOnlyAdmin):
    list_display = ['enrollment', 'topic', 'correct_count', 'total_count', 'started_at', 'completed_at']
    list_filter = ['topic__course', 'topic']
    inlines = [AttemptAnswerInline]
