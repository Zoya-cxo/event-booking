"""Views for the accounts API."""

from rest_framework import generics, permissions
from rest_framework_simplejwt.views import TokenObtainPairView

from .serializers import LoginSerializer, RegisterSerializer


class RegisterView(generics.CreateAPIView):
    """POST /api/auth/register: create a regular user account."""

    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]
    authentication_classes = []


class LoginView(TokenObtainPairView):
    """POST /api/auth/login: exchange email and password for JWT tokens."""

    serializer_class = LoginSerializer
