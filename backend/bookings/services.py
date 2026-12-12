"""Booking rules, kept out of the views so they can be tested without HTTP."""

from django.db import transaction
from django.db.models import F
from django.utils import timezone
from rest_framework.exceptions import NotFound

from config.exceptions import Conflict
from events.models import Event

from .models import Booking


def book_event(user, event_id, tickets):
    """Book `tickets` seats of an event for `user` and return the booking.

    The seats are taken by one UPDATE that only matches if the event has not
    started and still has enough seats. The database locks the row for that
    statement, so two people booking the last seat at the same moment cannot
    both succeed. Reading the seats, checking in Python and saving would let
    both requests read the same number.
    """
    with transaction.atomic():
        taken = Event.objects.filter(
            pk=event_id,
            starts_at__gt=timezone.now(),
            seats_available__gte=tickets,
        ).update(seats_available=F("seats_available") - tickets)

        if not taken:
            raise _why_booking_failed(event_id)

        event = Event.objects.get(pk=event_id)
        return Booking.objects.create(
            user=user,
            event=event,
            tickets=tickets,
            unit_price_paise=event.price_paise,
            total_price_paise=event.price_paise * tickets,
        )


def _why_booking_failed(event_id):
    """Pick the error for a failed seat update: 404, started, or too few seats."""
    event = Event.objects.filter(pk=event_id).first()
    if event is None:
        return NotFound("Event not found.")
    if event.starts_at <= timezone.now():
        return Conflict("This event has already started.")
    return Conflict("Not enough seats available.")
