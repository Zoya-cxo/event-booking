"""Tests for POST /api/events: only an admin can create an event."""

from datetime import timedelta

import pytest
from django.apps import apps
from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework.test import APIClient

User = get_user_model()

pytestmark = pytest.mark.django_db

URL = "/api/events"
PASSWORD = "a-strong-pass-123"


def saved_events():
    return apps.get_model("events", "Event").objects


def payload(**changes):
    data = {
        "name": "Indie Night",
        "code": "IND-1",
        "venue": "Phoenix Hall",
        "category": "Music",
        "starts_at": (timezone.now() + timedelta(days=30)).isoformat(),
        "price_paise": 49900,
        "seats_available": 100,
    }
    data.update(changes)
    return data


def client_for(user=None):
    client = APIClient()
    if user:
        client.force_authenticate(user)
    return client


@pytest.fixture
def admin():
    user = User.objects.create_user(
        email="admin@example.com", password=PASSWORD, is_staff=True
    )
    return client_for(user)


def test_admin_creates_an_event(admin):
    response = admin.post(URL, payload(), format="json")

    assert response.status_code == 201
    assert response.data["id"]
    assert response.data["code"] == "IND-1"
    assert response.data["price_paise"] == 49900
    assert response.data["seats_available"] == 100
    assert saved_events().count() == 1


def test_regular_user_cannot_create_an_event():
    user = User.objects.create_user(email="user@example.com", password=PASSWORD)

    response = client_for(user).post(URL, payload(), format="json")

    assert response.status_code == 403


def test_creating_an_event_requires_login():
    response = client_for().post(URL, payload(), format="json")

    assert response.status_code == 401


def test_code_is_trimmed_and_uppercased(admin):
    response = admin.post(URL, payload(code="  ind-1 "), format="json")

    assert response.status_code == 201
    assert saved_events().get().code == "IND-1"


def test_duplicate_code_in_another_case_is_rejected(admin):
    admin.post(URL, payload(), format="json")

    response = admin.post(URL, payload(code="ind-1"), format="json")

    assert response.status_code == 409
    assert saved_events().count() == 1


@pytest.mark.parametrize("field", list(payload()))
def test_every_field_is_required(admin, field):
    data = payload()
    del data[field]

    response = admin.post(URL, data, format="json")

    assert response.status_code == 400
    assert field in response.data


@pytest.mark.parametrize(
    "field, value",
    [("price_paise", -1), ("seats_available", -1), ("seats_available", 1.5)],
)
def test_bad_numbers_are_rejected(admin, field, value):
    response = admin.post(URL, payload(**{field: value}), format="json")

    assert response.status_code == 400
    assert field in response.data
