from django.urls import path

from . import views

urlpatterns = [
    path("balance/", views.BalanceView.as_view()),
    path("promote/", views.PromoteToManagerView.as_view()),
]
