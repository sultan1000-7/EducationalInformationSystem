from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods, require_POST
from .forms import AvatarForm, ProfileForm, RegistrationForm
from .models import UserProfile
from .services import register_student, update_profile


@require_http_methods(['GET', 'POST'])
def register(request):
    if request.user.is_authenticated:
        return redirect('courses:list')
    form = RegistrationForm(request.POST if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        try:
            user = register_student(form)
        except IntegrityError:
            form.add_error(None, 'Не удалось создать аккаунт. Проверьте имя пользователя и повторите попытку.')
        else:
            login(request, user)
            messages.success(request, 'Аккаунт создан.')
            return redirect('courses:list')
    return render(request, 'accounts/register.html', {'form': form})


@login_required
@require_http_methods(['GET', 'POST'])
def profile(request):
    current = get_object_or_404(UserProfile, user=request.user)
    form = ProfileForm(request.POST if request.method == 'POST' else None, instance=current)
    if request.method == 'POST' and form.is_valid():
        update_profile(form)
        messages.success(request, 'Профиль обновлён.')
        return redirect('accounts:profile')
    return render(request, 'accounts/profile.html', {'profile': current, 'form': form, 'avatar_form': AvatarForm()})


@login_required
@require_POST
def avatar_update(request):
    current = get_object_or_404(UserProfile, user=request.user)
    form = AvatarForm(request.POST, request.FILES)
    if form.is_valid():
        current.avatar = form.cleaned_data['avatar']
        current.save(update_fields=['avatar'])
        messages.success(request, 'Изображение обновлено.')
        return redirect('accounts:profile')
    return render(request, 'accounts/profile.html', {'profile': current, 'form': ProfileForm(instance=current), 'avatar_form': form}, status=400)
