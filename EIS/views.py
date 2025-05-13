import os

from datetime import datetime
from .models import UserProfile
from django.shortcuts import render
from .forms import ProfileImageForm
from django.http import JsonResponse
from django.shortcuts import redirect
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.views.decorators.http import require_POST, require_GET
from django.views.decorators.csrf import csrf_protect, ensure_csrf_cookie


@require_POST
@csrf_protect
def ajax_login(request):
    username = request.POST.get('username')
    password = request.POST.get('password')

    user = authenticate(request, username=username, password=password)
    if user is not None:
        login(request, user)
        return JsonResponse({'status': 'success', 'message': 'Вход выполнен'})
    else:
        return JsonResponse({'status': 'error', 'message': 'Неверный логин или пароль'})


@require_POST
@csrf_protect
def register_user(request):
    username = request.POST.get('username').strip()
    email = request.POST.get('email').strip()
    password1 = request.POST.get('password1')
    password2 = request.POST.get('password2')

    csrf_token = request.META.get("CSRF_COOKIE")
    header_token = request.META.get("HTTP_X_CSRFTOKEN")

    print("CSRF_TOKEN from cookie:", csrf_token)
    print("CSRF_TOKEN from header:", header_token)

    errors = {}

    if not username:
        errors['username'] = 'Введите имя пользователя'
    if not email:
        errors['email'] = 'Введите email'
    if not password1:
        errors['password1'] = 'Введите пароль'
    if not password2:
        errors['password2'] = 'Повторите пароль'

    if password1 and password2 and password1 != password2:
        errors['password2'] = 'Пароли не совпадают'

    if User.objects.filter(username=username).exists():
        errors['username'] = 'Имя пользователя уже занято'

    if User.objects.filter(email=email).exists():
        errors['email'] = 'Почта уже используется'

    if errors:
        return JsonResponse({'status': 'error', 'message': errors})

    try:
        user = User.objects.create_user(username=username, email=email, password=password1)
        user.save()

        UserProfile.objects.create(user=user)

        # login(request, user)  # авторизация сразу после регистрации (по желанию)

        return JsonResponse({'status': 'ok'})
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)})


@require_GET
@ensure_csrf_cookie
def registration(request):
    if request.user.is_authenticated:
        return redirect('main')

    return render(request, "register.html")


@require_GET
@csrf_protect
@ensure_csrf_cookie
def profile(request):
    if not request.user.is_authenticated:
        return redirect('registration')

    user_profile = request.user.userprofile
    # Проверим, существует ли файл изображения
    profile_picture_url = user_profile.profile_picture.url if os.path.exists(
        user_profile.profile_picture.path) else None

    return render(request, 'profile.html', {'profile_picture_url': profile_picture_url})


@require_POST
@csrf_protect
def update_profile(request):
    csrf_token = request.META.get("CSRF_COOKIE")
    header_token = request.META.get("HTTP_X_CSRFTOKEN")

    print("CSRF_TOKEN from cookie:", csrf_token)
    print("CSRF_TOKEN from header:", header_token)

    user = request.user
    if not user.is_authenticated:
        return JsonResponse({'status': 'error', 'message': 'Вы не авторизованы'}, status=403)

    first_name = request.POST.get('first_name').strip()
    last_name = request.POST.get('last_name').strip()
    middle_name = request.POST.get('middle_name').strip()
    date_of_birth = request.POST.get('date_of_birth')
    role = request.POST.get('role')

    # if date_of_birth:
    #     try:
    #         date_of_birth = datetime.strptime(date_of_birth, '%d.%m.%Y').date()
    #     except ValueError:
    #         return JsonResponse({'status': 'error', 'message': 'Неверный формат даты. Ожидается YYYY-MM-DD'},
    #                             status=400)
    # else:
    #     date_of_birth = None

    if date_of_birth == '':
        date_of_birth = None

    print(f'first_name: {first_name}')
    print(f'last_name: {last_name}')
    print(f'middle_name: {middle_name}')
    print(f'date_of_birth: {date_of_birth}')
    print(f'role: {role}')

    user.first_name = first_name
    user.last_name = last_name
    user.save()

    profile = user.userprofile
    profile.middle_name = middle_name
    if not profile.role and role:
        profile.role = role
    profile.date_of_birth = date_of_birth
    profile.save()

    return JsonResponse({'status': 'ok'})


@require_POST
@csrf_protect
def update_profile_image(request):
    if request.user.is_authenticated:
        user_profile = request.user.userprofile
        image_file = request.FILES.get('profile_picture')
        if image_file:
            user_profile.profile_picture.save(image_file.name, image_file)
            return JsonResponse({
                'status': 'ok',
                'image_url': user_profile.profile_picture.url
            })
    return redirect('main')  # Перенаправление на страницу профиля


@require_GET
@ensure_csrf_cookie
def main(request):
    if request.user.is_authenticated:
        print("Пользователь вошёл в систему:", request.user.username)

        user_profile = request.user.userprofile
        # Проверим, существует ли файл изображения
        profile_picture_url = user_profile.profile_picture.url if os.path.exists(user_profile.profile_picture.path) \
            else None

        return render(request, "index.html", {'profile_picture_url': profile_picture_url})
    else:
        print("Гость")
    return render(request, "index.html")


@require_POST
def logout_view(request):
    logout(request)
    return redirect('main')


@require_GET
def redirect_to_main(request):
    return redirect("main")


def clear_DB():
    User.objects.filter(is_staff=False, is_superuser=False).delete()
