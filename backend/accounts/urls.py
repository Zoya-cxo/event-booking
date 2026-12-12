"""URL routes under /api/auth/. No trailing slash, to match the assignment."""

from django.urls import path

from .views import CurrentUserView, LoginView, RegisterView

urlpatterns = [
    path("register", RegisterView.as_view(), name="register"),
    path("login", LoginView.as_view(), name="login"),
    path("me", CurrentUserView.as_view(), name="me"),
]
