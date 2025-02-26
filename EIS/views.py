from http.client import responses

from .models import User
from django.shortcuts import render
from django.http import JsonResponse
from django.shortcuts import redirect



def registration(request):
    if request.method == "GET":
        clear_DB()
        return render(request, "registration.html")
    elif request.method == "POST":
        username = request.POST["username"]
        password = request.POST["password"]
        email = request.POST["email"]
        role = request.POST["role"]
        first_name = request.POST["first_name"]
        last_name = request.POST["last_name"]
        date_of_birth = request.POST["date_of_birth"]
        # profile_picture = request.POST["profile_picture"]

        user = User.objects.create(username=username, password=password, email=email, role=role, first_name=first_name,
                                   last_name=last_name, date_of_birth=date_of_birth)
        user.save()

        return JsonResponse({'status': 'ok'})

def main(request):
    if request.method == "GET":
        page = request.GET.get("page")
        if page == "contacts":
            return render(request, "contacts.html")
        elif page == "about_us":
            return render(request, "about_us.html")
        else:
            return render(request, "main.html")


def redirect_to_main(request):
    if request.method == "GET":
        return redirect("main")
    elif request.method == "POST":
        return JsonResponse({'statis' : 'invalid'})


def clear_DB():
    User.objects.all().delete()
