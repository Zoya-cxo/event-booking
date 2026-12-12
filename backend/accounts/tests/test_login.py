"""Tests for POST /api/auth/login (SimpleJWT, email as the username)."""

import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

User = get_user_model()

pytestmark = pytest.mark.django_db

URL = "/api/auth/login"
EMAIL = "alice@example.com"
PASSWORD = "a-strong-pass-123"


@pytest.fixture
def client():
    return APIClient()


@pytest.fixture
def user():
    return User.objects.create_user(email=EMAIL, password=PASSWORD)


def test_login_returns_access_and_refresh_tokens(client, user):
    response = client.post(URL, {"email": EMAIL, "password": PASSWORD}, format="json")

    assert response.status_code == 200
    assert response.data["access"]
    assert response.data["refresh"]


@pytest.mark.parametrize(
    "email",
    ["ALICE@example.com", "  alice@example.com  ", "  ALICE@Example.COM "],
    ids=["upper-case", "stray-spaces", "both"],
)
def test_login_ignores_email_case_and_stray_spaces(client, user, email):
    response = client.post(URL, {"email": email, "password": PASSWORD}, format="json")

    assert response.status_code == 200
    assert response.data["access"]


def test_login_rejects_a_wrong_password(client, user):
    response = client.post(URL, {"email": EMAIL, "password": "wrong-pass-999"}, format="json")

    assert response.status_code == 401
    assert "access" not in response.data


def test_login_rejects_an_unknown_email(client):
    response = client.post(URL, {"email": "nobody@example.com", "password": PASSWORD}, format="json")

    assert response.status_code == 401
    assert "access" not in response.data


def test_login_error_does_not_reveal_whether_the_email_exists(client, user):
    wrong_password = client.post(URL, {"email": EMAIL, "password": "wrong-pass-999"}, format="json")
    unknown_email = client.post(URL, {"email": "nobody@example.com", "password": PASSWORD}, format="json")

    assert wrong_password.status_code == unknown_email.status_code == 401
    assert wrong_password.data == unknown_email.data


def test_login_rejects_an_inactive_user(client, user):
    user.is_active = False
    user.save()

    response = client.post(URL, {"email": EMAIL, "password": PASSWORD}, format="json")

    assert response.status_code == 401


@pytest.mark.parametrize(
    "payload",
    [{"password": PASSWORD}, {"email": EMAIL}, {}],
    ids=["no-email", "no-password", "empty"],
)
def test_login_rejects_missing_fields(client, user, payload):
    response = client.post(URL, payload, format="json")

    assert response.status_code == 400
