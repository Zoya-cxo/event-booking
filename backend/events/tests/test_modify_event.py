"""Tests for PUT and DELETE on /api/events/<id>: admin only."""

from datetime import timedelta

import pytest
from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework.test import APIClient

from events.models import Event

User = get_user_model()

pytestmark = pytest.mark.django_db

PASSWORD = "a-strong-pass-123"


def make_event(code="EV-1", **changes):
    data = {
        "code": code,
        "name": "Indie Night",
        "venue": "Phoenix Hall",
        "category": "Music",
        "starts_at": timezone.now() + timedelta(days=10),
        "price_paise": 49900,
        "seats_available": 100,
    }
    data.update(changes)
    return Event.objects.create(**data)


def update_payload(**changes):
    data = {
        "name": "Jazz Night",
        "code": "EV-1",
        "venue": "Blue Room",
        "category": "Jazz",
        "starts_at": (timezone.now() + timedelta(days=20)).isoformat(),
        "price_paise": 59900,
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


@pytest.fixture
def regular():
    user = User.objects.create_user(email="user@example.com", password=PASSWORD)
    return client_for(user)


def url(event):
    return f"/api/events/{event.id}"


def test_admin_updates_an_event(admin):
    event = make_event()

    response = admin.put(url(event), update_payload(), format="json")

    assert response.status_code == 200
    event.refresh_from_db()
    assert (event.name, event.venue, event.category) == ("Jazz Night", "Blue Room", "Jazz")
    assert event.price_paise == 59900


def test_update_ignores_the_seats_field(admin):
    event = make_event(seats_available=100)

    response = admin.put(url(event), update_payload(seats_available=5), format="json")

    assert response.status_code == 200
    event.refresh_from_db()
    assert event.seats_available == 100


def test_update_can_keep_the_events_own_code(admin):
    event = make_event("EV-1")

    response = admin.put(url(event), update_payload(code="ev-1"), format="json")

    assert response.status_code == 200
    event.refresh_from_db()
    assert event.code == "EV-1"


def test_update_to_another_events_code_is_409(admin):
    make_event("TAKEN")
    event = make_event("EV-1")

    response = admin.put(url(event), update_payload(code="taken"), format="json")

    assert response.status_code == 409
    event.refresh_from_db()
    assert event.code == "EV-1"


def test_update_with_a_missing_field_is_400(admin):
    event = make_event()
    data = update_payload()
    del data["venue"]

    response = admin.put(url(event), data, format="json")

    assert response.status_code == 400
    assert "venue" in response.data


def test_regular_user_cannot_update(regular):
    event = make_event()

    response = regular.put(url(event), update_payload(), format="json")

    assert response.status_code == 403
    event.refresh_from_db()
    assert event.name == "Indie Night"


def test_update_requires_login():
    event = make_event()

    response = client_for().put(url(event), update_payload(), format="json")

    assert response.status_code == 401


def test_update_of_an_unknown_event_is_404(admin):
    assert admin.put("/api/events/999999", update_payload(), format="json").status_code == 404


def test_admin_deletes_an_event(admin):
    event = make_event()

    response = admin.delete(url(event))

    assert response.status_code == 204
    assert not Event.objects.filter(id=event.id).exists()


def test_regular_user_cannot_delete(regular):
    event = make_event()

    response = regular.delete(url(event))

    assert response.status_code == 403
    assert Event.objects.filter(id=event.id).exists()


def test_delete_requires_login():
    event = make_event()

    assert client_for().delete(url(event)).status_code == 401


def test_delete_of_an_unknown_event_is_404(admin):
    assert admin.delete("/api/events/999999").status_code == 404
