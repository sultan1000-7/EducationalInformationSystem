from .models import UserProfile
from django.shortcuts import render
from django.http import JsonResponse
from django.shortcuts import redirect
from django.contrib.auth.models import User
from django.views.decorators.csrf import ensure_csrf_cookie

def login(request):
    if request.method == 'POST':
        pass

@ensure_csrf_cookie
def registration(request):
    if request.method == "GET":
        clear_DB()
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

def main(request):
    if request.method == "GET":
        return render(request, "index.html")


def redirect_to_main(request):
    if request.method == "GET":
        return redirect("main")
    elif request.method == "POST":
        return JsonResponse({'statis' : 'invalid'})


def clear_DB():
    User.objects.filter(is_staff=False, is_superuser=False).delete()

