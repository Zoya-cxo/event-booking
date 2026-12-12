"""Tests for POST /api/events/<id>/book."""

from datetime import timedelta

import pytest
from django.apps import apps
from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework.test import APIClient

from events.models import Event

User = get_user_model()

pytestmark = pytest.mark.django_db

PASSWORD = "a-strong-pass-123"


def saved_bookings():
    return apps.get_model("bookings", "Booking").objects


def make_event(code="EV-1", days=10, **changes):
    data = {
        "code": code,
        "name": "Indie Night",
        "venue": "Phoenix Hall",
        "category": "Music",
        "starts_at": timezone.now() + timedelta(days=days),
        "price_paise": 49900,
        "seats_available": 100,
    }
    data.update(changes)
    return Event.objects.create(**data)


@pytest.fixture
def user():
    return User.objects.create_user(email="user@example.com", password=PASSWORD)


@pytest.fixture
def client(user):
    api_client = APIClient()
    api_client.force_authenticate(user)
    return api_client


def book(client, event, tickets):
    return client.post(f"/api/events/{event.id}/book", {"tickets": tickets}, format="json")


def seats_left(event):
    event.refresh_from_db()
    return event.seats_available


def test_booking_is_confirmed_and_takes_the_seats(client, user):
    event = make_event(seats_available=100, price_paise=49900)

    response = book(client, event, 3)

    assert response.status_code == 201
    assert response.data["id"]
    assert response.data["event"] == event.id
    assert response.data["tickets"] == 3
    assert response.data["total_price_paise"] == 149700
    assert response.data["status"] == "confirmed"
    assert response.data["booked_at"]
    assert seats_left(event) == 97
    assert saved_bookings().get().user == user


def test_total_keeps_the_price_at_booking_time(client):
    event = make_event(price_paise=49900)
    book(client, event, 2)

    event.price_paise = 99900
    event.save()

    booking = saved_bookings().get()
    assert booking.total_price_paise == 99800


def test_all_remaining_seats_can_be_booked(client):
    event = make_event(seats_available=5)

    response = book(client, event, 5)

    assert response.status_code == 201
    assert seats_left(event) == 0


def test_a_second_booking_that_no_longer_fits_is_409(client):
    event = make_event(seats_available=10)
    assert book(client, event, 6).status_code == 201

    response = book(client, event, 6)

    assert response.status_code == 409
    assert seats_left(event) == 4
    assert saved_bookings().count() == 1


def test_a_sold_out_event_is_409(client):
    event = make_event(seats_available=0)

    response = book(client, event, 1)

    assert response.status_code == 409
    assert saved_bookings().count() == 0


def test_more_tickets_than_seats_is_409_and_changes_nothing(client):
    event = make_event(seats_available=10)

    response = book(client, event, 50)

    assert response.status_code == 409
    assert seats_left(event) == 10
    assert saved_bookings().count() == 0


@pytest.mark.parametrize(
    "tickets",
    [0, -1, 1.5, "abc", None],
    ids=["zero", "negative", "fraction", "text", "null"],
)
def test_bad_ticket_counts_are_400_and_change_nothing(client, tickets):
    event = make_event(seats_available=10)

    response = book(client, event, tickets)

    assert response.status_code == 400
    assert seats_left(event) == 10
    assert saved_bookings().count() == 0


def test_tickets_is_required(client):
    event = make_event(seats_available=10)

    response = client.post(f"/api/events/{event.id}/book", {}, format="json")

    assert response.status_code == 400
    assert seats_left(event) == 10


def test_an_event_that_has_started_is_409(client):
    event = make_event(days=-1, seats_available=10)

    response = book(client, event, 1)

    assert response.status_code == 409
    assert seats_left(event) == 10
    assert saved_bookings().count() == 0


def test_an_unknown_event_is_404(client):
    response = client.post("/api/events/999999/book", {"tickets": 1}, format="json")

    assert response.status_code == 404


def test_booking_requires_login():
    event = make_event()

    response = book(APIClient(), event, 1)

    assert response.status_code == 401
