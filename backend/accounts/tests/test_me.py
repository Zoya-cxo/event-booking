"""Tests for GET /api/auth/me (the logged-in user's own details)."""

import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

User = get_user_model()

pytestmark = pytest.mark.django_db

URL = "/api/auth/me"
PASSWORD = "a-strong-pass-123"


@pytest.fixture
def client():
    return APIClient()


@pytest.fixture
def user():
    return User.objects.create_user(email="alice@example.com", password=PASSWORD)


def authenticate(client, token):
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")


def test_me_returns_the_logged_in_users_details(client, user):
    authenticate(client, RefreshToken.for_user(user).access_token)

    response = client.get(URL)

    assert response.status_code == 200
    assert response.data["id"] == user.id
    assert response.data["email"] == "alice@example.com"
    assert response.data["is_staff"] is False
    assert "password" not in response.data


def test_me_shows_that_an_admin_is_staff(client):
    admin = User.objects.create_superuser(email="admin@example.com", password=PASSWORD)
    authenticate(client, RefreshToken.for_user(admin).access_token)

    response = client.get(URL)

    assert response.status_code == 200
    assert response.data["is_staff"] is True


def test_me_requires_a_token(client):
    response = client.get(URL)

    assert response.status_code == 401


def test_me_rejects_a_garbage_token(client):
    authenticate(client, "not-a-real-token")

    response = client.get(URL)

    assert response.status_code == 401


def test_me_rejects_a_refresh_token_used_as_an_access_token(client, user):
    authenticate(client, RefreshToken.for_user(user))

    response = client.get(URL)

    assert response.status_code == 401


def test_me_rejects_a_token_of_a_deactivated_user(client, user):
    token = RefreshToken.for_user(user).access_token
    user.is_active = False
    user.save()
    authenticate(client, token)

    response = client.get(URL)

    assert response.status_code == 401
