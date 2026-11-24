from django.shortcuts import render

# Create your views here.
from django.shortcuts import render

from students.models import Student


def home(request):
    context = {
        "school_name": "ISEP-AT — Institut Supérieur d'Enseignement Professionnel Amadou Trawaré de Diamniadio",
        "nb_students": Student.objects.count(),
        "nb_active": Student.objects.filter(active=True).count(),
    }
    return render(request, "pages/home.html", context)


def about(request):
    return render(request, "pages/about.html")
