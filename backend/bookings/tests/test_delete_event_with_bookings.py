"""An event that has any booking, even a cancelled one, cannot be deleted."""

import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from bookings.models import Booking
from events.models import Event

from .helpers import make_booking, make_event

User = get_user_model()

pytestmark = pytest.mark.django_db

PASSWORD = "a-strong-pass-123"


@pytest.fixture
def admin():
    user = User.objects.create_user(
        email="admin@example.com", password=PASSWORD, is_staff=True
    )
    client = APIClient()
    client.force_authenticate(user)
    return client


@pytest.mark.parametrize(
    "status",
    [Booking.Status.CONFIRMED, Booking.Status.CANCELLED],
    ids=["confirmed", "cancelled"],
)
def test_deleting_an_event_with_a_booking_is_409(admin, status):
    user = User.objects.create_user(email="user@example.com", password=PASSWORD)
    event = make_event()
    make_booking(user, event, status=status)

    response = admin.delete(f"/api/events/{event.id}")

    assert response.status_code == 409
    assert Event.objects.filter(id=event.id).exists()
    assert Booking.objects.count() == 1
