"""Booking model."""

from django.conf import settings
from django.db import models


class Booking(models.Model):
    """One user's booking of some tickets for one event.

    The unit price and the total are copied from the event at booking time,
    so a later price change does not change old bookings. Money is whole paise.
    """

    class Status(models.TextChoices):
        CONFIRMED = "confirmed"
        CANCELLED = "cancelled"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="bookings"
    )
    event = models.ForeignKey(
        "events.Event", on_delete=models.PROTECT, related_name="bookings"
    )
    tickets = models.PositiveIntegerField()
    unit_price_paise = models.PositiveIntegerField()
    total_price_paise = models.PositiveBigIntegerField()
    status = models.CharField(
        max_length=10, choices=Status.choices, default=Status.CONFIRMED
    )
    booked_at = models.DateTimeField(auto_now_add=True)
