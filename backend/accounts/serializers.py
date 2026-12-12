"""Serializers for the accounts API."""

from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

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
