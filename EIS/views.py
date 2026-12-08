import os

from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.views.decorators.csrf import csrf_protect, ensure_csrf_cookie
from django.views.decorators.http import require_POST, require_GET

from .models import UserProfile, Course, Category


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

        login(request, user)  # авторизация сразу после регистрации (по желанию)

        return JsonResponse({'status': 'ok'})
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)})


@require_GET
@ensure_csrf_cookie
def register(request):
    if request.user.is_authenticated:
        return redirect('main')

    return render(request, "register.html")


@require_GET
@csrf_protect
@ensure_csrf_cookie
@login_required(login_url='register')
def profile(request):
    user_profile = request.user.userprofile

    return render(request, 'profile.html', {'user_profile': user_profile})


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

    user_profile = user.userprofile
    user_profile.middle_name = middle_name
    if not user_profile.role and role:
        user_profile.role = role
    user_profile.date_of_birth = date_of_birth
    user_profile.save()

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

        return render(request, "index.html", {'user_profile': user_profile})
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


@require_GET
@ensure_csrf_cookie
def courses(request):
    profile_picture_url = None
    user_profile = None

    if request.user.is_authenticated:
        try:
            user_profile = request.user.userprofile
        except UserProfile.DoesNotExist:
            return redirect('main')  # или создавай профиль автоматически

        # Проверка, существует ли путь к изображению
        if user_profile.profile_picture and os.path.exists(user_profile.profile_picture.path):
            profile_picture_url = user_profile.profile_picture.url

    # Получаем все курсы
    course_list = Course.objects.all()

    return render(request, "courses.html", {
        'courses': course_list,
        'profile_picture_url': profile_picture_url,
        'user_profile': user_profile,
    })


@require_GET
@ensure_csrf_cookie
@login_required(login_url='register')
def add_course(request):
    return render(request, 'create_course.html')

@require_POST
@csrf_protect
@login_required
def create_course(request):
    csrf_token = request.META.get("CSRF_COOKIE")
    header_token = request.META.get("HTTP_X_CSRFTOKEN")

    print("CSRF_TOKEN from cookie:", csrf_token)
    print("CSRF_TOKEN from header:", header_token)

    title = request.POST.get('title')
    description = request.POST.get('description')
    category_names = request.POST.get('categories', '').split(',')
    image_file = request.FILES.get('course_image')

    course = Course.objects.create(
        title=title,
        description=description,
        teacher=request.user.userprofile,
    )

    if image_file:
        course.course_picture.save(image_file.name, image_file)

    for name in category_names:
        name = name.strip()
        if name:
            category, _ = Category.objects.get_or_create(name=name)
            course.categories.add(category)

    return JsonResponse({'status': 'ok', 'course_id': course.pk})


@require_POST
@csrf_protect
def upload_course_image(request):


    if request.user.is_authenticated:
        course = Course
        image_file = request.FILES.get('course_image')
        if image_file:
            course.course_picture.save(image_file.name, image_file)
            return JsonResponse({
                'status': 'ok',
                'image_url': course.course_picture.url
            })
    return redirect('main/courses')  # Перенаправление на страницу профиля


@csrf_protect
@ensure_csrf_cookie
def category_autocomplete(request):
    query = request.GET.get('q', '')
    if query:
        categories = Category.objects.filter(name__istartswith=query).values_list('name', flat=True)[:10]
    else:
        categories = []
    return JsonResponse(list(categories), safe=False)


@csrf_protect
def check_category(request):
    query = request.GET.get('q', '').strip()
    exists = Category.objects.filter(name__iexact=query).exists()
    return JsonResponse({'exists': exists})


def clear_DB():
    User.objects.filter(is_staff=False, is_superuser=False).delete()


@require_GET
def learning_demo(request):
    """Isolated public prototype; no student data or database writes."""
    return render(request, "learning_demo.html")
