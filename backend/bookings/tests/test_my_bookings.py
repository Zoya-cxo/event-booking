"""Tests for GET /api/bookings/me."""

import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from bookings.models import Booking

from .helpers import make_booking, make_event

User = get_user_model()

pytestmark = pytest.mark.django_db

URL = "/api/bookings/me"
PASSWORD = "a-strong-pass-123"


@pytest.fixture
def user():
    return User.objects.create_user(email="user@example.com", password=PASSWORD)


@pytest.fixture
def client(user):
    api_client = APIClient()
    api_client.force_authenticate(user)
    return api_client


def test_lists_only_my_bookings_newest_first_including_cancelled(client, user):
    event = make_event()
    older = make_booking(user, event, tickets=1)
    newer = make_booking(user, event, tickets=2, status=Booking.Status.CANCELLED)
    other = User.objects.create_user(email="other@example.com", password=PASSWORD)
    make_booking(other, event, tickets=3)

    response = client.get(URL)

    assert response.status_code == 200
    assert [booking["id"] for booking in response.data] == [newer.id, older.id]


def test_each_booking_shows_what_the_page_needs(client, user):
    event = make_event(price_paise=49900)
    make_booking(user, event, tickets=2)

    booking = client.get(URL).data[0]

    assert booking["event"] == event.id
    assert booking["event_name"] == "Indie Night"
    assert booking["event_venue"] == "Phoenix Hall"
    assert booking["event_starts_at"]
    assert booking["tickets"] == 2
    assert booking["total_price_paise"] == 99800
    assert booking["status"] == "confirmed"
    assert booking["booked_at"]


def test_no_bookings_is_an_empty_list(client):
    response = client.get(URL)

    assert response.status_code == 200
    assert response.data == []


def test_listing_requires_login():
    assert APIClient().get(URL).status_code == 401
