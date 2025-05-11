from .models import UserProfile
from django.shortcuts import render
from django.http import JsonResponse
from django.shortcuts import redirect
from django.contrib.auth.models import User
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_POST, require_GET
from django.contrib.auth import authenticate, login, logout


@require_POST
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
    username = request.POST.get('username')
    email = request.POST.get('email')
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


@ensure_csrf_cookie
def registration(request):
    if request.user.is_authenticated:
        return redirect('main')
    if request.method == "GET":
        return render(request, "register.html")
    elif request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        password1 = request.POST.get("password1")
        password2 = request.POST.get("password2")

        role = request.POST.get("role")
        first_name = request.POST.get("first_name")
        last_name = request.POST.get("last_name")
        date_of_birth = request.POST.get("date_of_birth")
        profile_picture = request.FILES.get("profile_picture")

        csrf_token = request.META.get("CSRF_COOKIE")
        header_token = request.META.get("HTTP_X_CSRFTOKEN")

        print("CSRF_TOKEN from cookie:", csrf_token)
        print("CSRF_TOKEN from header:", header_token)

        if password1 != password2:
            return JsonResponse({'status': 'error', 'message': 'Пароли не совпадают'})

        if User.objects.filter(username=username).exists():
            return JsonResponse({'status': 'error', 'message': 'Пользователь уже существует'})

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password1,
            first_name=first_name or "",
            last_name=last_name or ""
        )

        user.save()

        profile = UserProfile.objects.create(
            user=user,
            role=role,
            date_of_birth=date_of_birth,
            profile_picture=profile_picture
        )

        profile.save()

        return JsonResponse({'status': 'ok'})
    return JsonResponse({'status': 'error', 'message': 'Метод не поддерживается'}, status=405)


@require_GET
@ensure_csrf_cookie
def main(request):
    if request.user.is_authenticated:
        print("Пользователь вошёл в систему:", request.user.username)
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
