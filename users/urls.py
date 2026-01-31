from django.urls import path

from . import views

urlpatterns = [
    path("profile/", views.ProfileView.as_view(), name="profile"),
    path("promote/", views.PromoteToManagerView.as_view(), name="promote"),
    path("charge/", views.ChargeView.as_view(), name="charge"),
]
