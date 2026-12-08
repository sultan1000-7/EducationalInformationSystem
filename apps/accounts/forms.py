from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from django.utils import timezone
from apps.core.forms import SafeImageField
from .models import UserProfile

User = get_user_model()


class RegistrationForm(UserCreationForm):
    email = forms.EmailField(label='Электронная почта', max_length=254)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'email')

    def clean_email(self):
        email = self.cleaned_data['email'].strip()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('Эта почта уже используется.')
        return email


class ProfileForm(forms.ModelForm):
    first_name = forms.CharField(label='Имя', max_length=User._meta.get_field('first_name').max_length, required=False)
    last_name = forms.CharField(label='Фамилия', max_length=User._meta.get_field('last_name').max_length, required=False)

    class Meta:
        model = UserProfile
        fields = ('last_name', 'first_name', 'middle_name', 'date_of_birth')
        widgets = {'date_of_birth': forms.DateInput(format='%Y-%m-%d', attrs={'type': 'date'})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.initial.update(first_name=self.instance.user.first_name, last_name=self.instance.user.last_name)

    def clean_date_of_birth(self):
        value = self.cleaned_data['date_of_birth']
        if value and value > timezone.localdate():
            raise forms.ValidationError('Дата рождения не может быть в будущем.')
        return value


class AvatarForm(forms.Form):
    avatar = SafeImageField(label='Изображение профиля', widget=forms.FileInput(attrs={'accept': 'image/jpeg,image/png,image/webp', 'data-crop': '1'}))
