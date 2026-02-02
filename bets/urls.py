from django.urls import path

from . import views

urlpatterns = [
    path("", views.BetListView.as_view()),
    path("<int:pk>/", views.BetDetailView.as_view()),
]
