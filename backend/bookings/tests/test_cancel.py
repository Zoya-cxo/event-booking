"""Tests for POST /api/bookings/<id>/cancel: only the booking's owner."""

from datetime import timedelta

import pytest
from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework.test import APIClient

from .helpers import make_booking, make_event

User = get_user_model()

pytestmark = pytest.mark.django_db

PASSWORD = "a-strong-pass-123"


def client_for(user=None):
    client = APIClient()
    if user:
        client.force_authenticate(user)
    return client


@pytest.fixture
def owner():
    return User.objects.create_user(email="owner@example.com", password=PASSWORD)


def cancel(client, booking):
    return client.post(f"/api/bookings/{booking.id}/cancel")


def test_owner_cancels_and_the_seats_come_back(owner):
    event = make_event(seats_available=90)
    booking = make_booking(owner, event, tickets=10)

    response = cancel(client_for(owner), booking)

    assert response.status_code == 200
    assert response.data["status"] == "cancelled"
    booking.refresh_from_db()
    event.refresh_from_db()
    assert booking.status == "cancelled"
    assert event.seats_available == 100


def test_cancelling_twice_is_409_and_the_seats_return_only_once(owner):
    event = make_event(seats_available=90)
    booking = make_booking(owner, event, tickets=10)
    client = client_for(owner)
    assert cancel(client, booking).status_code == 200

    response = cancel(client, booking)

    assert response.status_code == 409
    event.refresh_from_db()
    assert event.seats_available == 100


def test_cancelling_after_the_event_started_is_409(owner):
    event = make_event(seats_available=90)
    booking = make_booking(owner, event, tickets=10)
    event.starts_at = timezone.now() - timedelta(hours=1)
    event.save()

    response = cancel(client_for(owner), booking)

    assert response.status_code == 409
    booking.refresh_from_db()
    event.refresh_from_db()
    assert booking.status == "confirmed"
    assert event.seats_available == 90


def test_someone_elses_booking_is_404_and_stays_confirmed(owner):
    event = make_event(seats_available=90)
    booking = make_booking(owner, event, tickets=10)
    other = User.objects.create_user(email="other@example.com", password=PASSWORD)

    response = cancel(client_for(other), booking)

    assert response.status_code == 404
    booking.refresh_from_db()
    event.refresh_from_db()
    assert booking.status == "confirmed"
    assert event.seats_available == 90


def test_an_admin_cannot_cancel_another_users_booking(owner):
    event = make_event(seats_available=90)
    booking = make_booking(owner, event, tickets=10)
    admin = User.objects.create_user(
        email="admin@example.com", password=PASSWORD, is_staff=True
    )

    response = cancel(client_for(admin), booking)

    assert response.status_code == 404
    booking.refresh_from_db()
    assert booking.status == "confirmed"


def test_an_unknown_booking_is_404(owner):
    response = client_for(owner).post("/api/bookings/999999/cancel")

    assert response.status_code == 404


def test_cancelling_requires_login(owner):
    booking = make_booking(owner, make_event())

    assert cancel(client_for(), booking).status_code == 401
