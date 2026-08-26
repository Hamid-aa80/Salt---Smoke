from django.urls import path

from .views import frontend_file

urlpatterns = [
    path("", frontend_file, {"filename": "index.html"}),
    path("submit.html", frontend_file, {"filename": "submit.html"}),
]
