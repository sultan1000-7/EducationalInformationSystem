from django.db import transaction
from .models import UserProfile


@transaction.atomic
def register_student(form):
    user = form.save()
    UserProfile.objects.get_or_create(user=user)
    return user


@transaction.atomic
def update_profile(form):
    profile = form.save(commit=False)
    profile.save(update_fields=['middle_name', 'date_of_birth'])
    user = profile.user
    user.first_name = form.cleaned_data['first_name']
    user.last_name = form.cleaned_data['last_name']
    user.save(update_fields=['first_name', 'last_name'])
    return profile
