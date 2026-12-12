"""Serializers for the accounts API."""

from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from config.exceptions import Conflict

User = get_user_model()


class RegisterSerializer(serializers.ModelSerializer):
    """Validates a sign-up request and creates a regular (non-admin) user.

    Only email and password are read from the request. Anything else,
    such as is_staff, is ignored.
    """

    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, validators=[validate_password])

    class Meta:
        model = User
        fields = ["id", "email", "password"]

    def validate_email(self, value):
        # A clash with an existing account is a conflict (409), not bad input (400).
        if User.objects.filter(email__iexact=value.strip()).exists():
            raise Conflict("An account with this email already exists.")
        return value

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class LoginSerializer(TokenObtainPairSerializer):
    """Issues JWT tokens for an email and password.

    SimpleJWT looks users up with an exact match, so the email is cleaned
    the same way save() cleans it before the lookup.
    """

    def validate(self, attrs):
        attrs[self.username_field] = attrs[self.username_field].strip().lower()
        return super().validate(attrs)


class CurrentUserSerializer(serializers.ModelSerializer):
    """The logged-in user's own details. Read-only, never includes the password."""

    class Meta:
        model = User
        fields = ["id", "email", "is_staff"]
        read_only_fields = fields
