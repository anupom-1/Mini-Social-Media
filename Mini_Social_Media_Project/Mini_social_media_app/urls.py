from django.urls import path
from . import views

urlpatterns = [
    path("", views.DashBoardView.as_view(), name="DashBoard"),
    path("LogIn/", views.LogInView.as_view(), name="LogIn"),
    path("LogOut/", views.LogOutView.as_view(), name="Logout"),
    path("Register/", views.RegisterView.as_view(), name="Register")
]