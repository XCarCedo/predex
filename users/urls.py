from django.urls import path

from . import views

urlpatterns = [
    path("profile/", views.ProfileView.as_view()),
    path("promote/", views.PromoteToManagerView.as_view()),
]
