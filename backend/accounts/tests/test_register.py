"""Tests for POST /api/auth/register."""

import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

User = get_user_model()

pytestmark = pytest.mark.django_db

URL = "/api/auth/register"
PASSWORD = "a-strong-pass-123"


@pytest.fixture
def client():
    return APIClient()


def test_register_creates_a_user_and_hides_the_password(client):
    response = client.post(
        URL, {"email": "new@example.com", "password": PASSWORD}, format="json"
    )

    assert response.status_code == 201
    assert response.data["email"] == "new@example.com"
    assert "password" not in response.data
    assert User.objects.get(email="new@example.com").check_password(PASSWORD)


def test_register_ignores_admin_flags(client):
    response = client.post(
        URL,
        {
            "email": "sneaky@example.com",
            "password": PASSWORD,
            "is_staff": True,
            "is_superuser": True,
        },
        format="json",
    )

    assert response.status_code == 201
    user = User.objects.get(email="sneaky@example.com")
    assert not user.is_staff
    assert not user.is_superuser


def test_register_rejects_a_duplicate_email_ignoring_case(client):
    User.objects.create_user(email="taken@example.com", password=PASSWORD)

    response = client.post(
        URL, {"email": "TAKEN@example.com", "password": PASSWORD}, format="json"
    )

    assert response.status_code == 409
    assert User.objects.count() == 1


@pytest.mark.parametrize(
    "payload",
    [
        {"password": PASSWORD},
        {"email": "not-an-email", "password": PASSWORD},
        {"email": "x@example.com"},
        {"email": "x@example.com", "password": "short"},
        {"email": "x@example.com", "password": "12345678"},
    ],
    ids=["no-email", "bad-email", "no-password", "short-password", "numeric-password"],
)
def test_register_rejects_bad_input(client, payload):
    response = client.post(URL, payload, format="json")

    assert response.status_code == 400
    assert User.objects.count() == 0
