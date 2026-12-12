"""Tests for POST /api/events/<id>/add-seats: admin only."""

from datetime import timedelta

import pytest
from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework.test import APIClient

from events.models import Event

User = get_user_model()

pytestmark = pytest.mark.django_db

PASSWORD = "a-strong-pass-123"


def make_event(seats_available=10):
    return Event.objects.create(
        code="EV-1",
        name="Indie Night",
        venue="Phoenix Hall",
        category="Music",
        starts_at=timezone.now() + timedelta(days=10),
        price_paise=49900,
        seats_available=seats_available,
    )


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


def add_seats(client, event_id, seats):
    return client.post(f"/api/events/{event_id}/add-seats", {"seats": seats}, format="json")


def test_admin_adds_seats(admin):
    event = make_event(seats_available=10)

    response = add_seats(admin, event.id, 5)

    assert response.status_code == 200
    assert response.data["seats_available"] == 15
    event.refresh_from_db()
    assert event.seats_available == 15


@pytest.mark.parametrize(
    "seats",
    [0, -1, 1.5, "abc", None, 10**10],
    ids=["zero", "negative", "fraction", "text", "null", "huge"],
)
def test_bad_seat_counts_are_400_and_change_nothing(admin, seats):
    event = make_event(seats_available=10)

    response = add_seats(admin, event.id, seats)

    assert response.status_code == 400
    event.refresh_from_db()
    assert event.seats_available == 10


def test_seats_is_required(admin):
    event = make_event()

    response = admin.post(f"/api/events/{event.id}/add-seats", {}, format="json")

    assert response.status_code == 400


def test_an_unknown_event_is_404(admin):
    assert add_seats(admin, 999999, 5).status_code == 404


def test_regular_user_cannot_add_seats():
    user = User.objects.create_user(email="user@example.com", password=PASSWORD)
    event = make_event(seats_available=10)

    response = add_seats(client_for(user), event.id, 5)

    assert response.status_code == 403
    event.refresh_from_db()
    assert event.seats_available == 10


def test_adding_seats_requires_login():
    event = make_event()

    assert add_seats(client_for(), event.id, 5).status_code == 401
