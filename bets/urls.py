from django.urls import path

from . import views

urlpatterns = [
    path("", views.BetListView.as_view()),
    path("<int:pk>/", views.BetDetailView.as_view()),
    path("<int:pk>/buy/", views.BuySharesView.as_view()),
    path("<int:pk>/end/", views.EndBetView.as_view()),
]
