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


def cancel_booking(user, booking_id):
    """Cancel the user's own booking and give its seats back, once.

    The booking row is locked first, so two cancel requests for the same
    booking run one after the other: the second one sees "cancelled" and
    gets a 409 instead of returning the seats a second time. Someone
    else's booking is reported as not found, so it does not confirm that
    the booking exists.
    """
    with transaction.atomic():
        booking = (
            Booking.objects.select_for_update(of=("self",))
            .select_related("event")
            .filter(pk=booking_id, user=user)
            .first()
        )
        if booking is None:
            raise NotFound("Booking not found.")
        if booking.status == Booking.Status.CANCELLED:
            raise Conflict("This booking is already cancelled.")
        if booking.event.starts_at <= timezone.now():
            raise Conflict("This event has already started.")

        Event.objects.filter(pk=booking.event_id).update(
            seats_available=F("seats_available") + booking.tickets
        )
        booking.status = Booking.Status.CANCELLED
        booking.save(update_fields=["status"])
        return booking


def _why_booking_failed(event_id):
    """Pick the error for a failed seat update: 404, started, or too few seats."""
    event = Event.objects.filter(pk=event_id).first()
    if event is None:
        return NotFound("Event not found.")
    if event.starts_at <= timezone.now():
        return Conflict("This event has already started.")
    return Conflict("Not enough seats available.")
