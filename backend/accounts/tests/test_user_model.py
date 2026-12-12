"""Tests for the custom User model: email is the login identifier."""

import pytest
from django.conf import settings
from django.contrib.auth import get_user_model
from django.db import IntegrityError

User = get_user_model()

pytestmark = pytest.mark.django_db

PASSWORD = "a-strong-pass-123"


def test_project_uses_the_accounts_user_model():
    assert settings.AUTH_USER_MODEL == "accounts.User"


def test_email_is_the_username_field():
    assert User.USERNAME_FIELD == "email"


def test_create_user_normalises_email_and_hashes_password():
    user = User.objects.create_user(email="  Fiora@Example.COM ", password=PASSWORD)

    assert user.email == "fiora@example.com"
    assert user.password != PASSWORD
    assert user.check_password(PASSWORD)


def test_create_user_makes_a_regular_active_user():
    user = User.objects.create_user(email="user@example.com", password=PASSWORD)

    assert user.is_active
    assert not user.is_staff
    assert not user.is_superuser


def test_create_user_requires_an_email():
    with pytest.raises(ValueError):
        User.objects.create_user(email="", password=PASSWORD)


def test_emails_are_unique_ignoring_case():
    User.objects.create_user(email="a@example.com", password=PASSWORD)

    with pytest.raises(IntegrityError):
        User.objects.create_user(email="A@Example.com", password=PASSWORD)


def test_create_superuser_sets_the_admin_flags():
    admin = User.objects.create_superuser(email="admin@example.com", password=PASSWORD)

    assert admin.is_staff
    assert admin.is_superuser


def test_email_is_normalised_on_direct_save():
    raw_email = "  Alice.Smith@Example.COM  "
    user = User.objects.create(email=raw_email)

    user.refresh_from_db()
    assert user.email == "alice.smith@example.com"
