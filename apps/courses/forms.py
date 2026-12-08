from django import forms
from apps.core.forms import SafeImageField
from .models import Course


class CourseForm(forms.ModelForm):
    cover = SafeImageField(label='Обложка', required=False, widget=forms.FileInput(attrs={'accept': 'image/jpeg,image/png,image/webp', 'data-crop': '1.7777778'}))

    class Meta:
        model = Course
        fields = ('title', 'description', 'categories', 'cover')
        widgets = {'description': forms.Textarea(attrs={'rows': 6}), 'categories': forms.CheckboxSelectMultiple()}

