"""NOT EXECUTED IN THIS SANDBOX. Moved out of users/urls.py — auth/* now
lives with the module that owns it."""
from django.urls import path

from user_authentication.views.user_authentication import LoginView, LogoutView, RefreshView

urlpatterns = [
    path("auth/login/", LoginView.as_view(), name="login"),
    path("auth/refresh/", RefreshView.as_view(), name="refresh"),
    path("auth/logout/", LogoutView.as_view(), name="logout"),
]
