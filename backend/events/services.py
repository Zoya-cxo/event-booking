"""Event rules kept out of the views."""

from django.db.models import F
from rest_framework.exceptions import NotFound

from .models import Event


def add_seats(event_id, seats):
    """Add seats to an event with one UPDATE, so parallel changes never overwrite each other."""
    changed = Event.objects.filter(pk=event_id).update(
        seats_available=F("seats_available") + seats
    )
    if not changed:
        raise NotFound("Event not found.")
    return Event.objects.get(pk=event_id)
