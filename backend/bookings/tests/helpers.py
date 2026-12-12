"""Small builders shared by the bookings tests."""

from datetime import timedelta

from django.utils import timezone

from bookings.models import Booking
from events.models import Event


def make_event(code="EV-1", days=10, **changes):
    data = {
        "code": code,
        "name": "Indie Night",
        "venue": "Phoenix Hall",
        "category": "Music",
        "starts_at": timezone.now() + timedelta(days=days),
        "price_paise": 49900,
        "seats_available": 90,
    }
    data.update(changes)
    return Event.objects.create(**data)


def make_booking(user, event, tickets=10, status=Booking.Status.CONFIRMED):
    return Booking.objects.create(
        user=user,
        event=event,
        tickets=tickets,
        unit_price_paise=event.price_paise,
        total_price_paise=event.price_paise * tickets,
        status=status,
    )
