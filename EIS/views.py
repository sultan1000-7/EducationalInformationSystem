from django.shortcuts import render



def main(request):
    if request.method == "GET":
        return render(request, "index.html")
