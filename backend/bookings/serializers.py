"""Serializers for the bookings API."""

from rest_framework import serializers

from .models import Booking


class BookRequestSerializer(serializers.Serializer):
    """The body of a booking request. Tickets must be a whole number >= 1."""

    tickets = serializers.IntegerField(min_value=1)


class BookingSerializer(serializers.ModelSerializer):
    """A booking as shown to its owner."""

    class Meta:
        model = Booking
        fields = [
            "id",
            "event",
            "tickets",
            "unit_price_paise",
            "total_price_paise",
            "status",
            "booked_at",
        ]
        read_only_fields = fields


class MyBookingSerializer(BookingSerializer):
    """A booking with the event details the My Bookings page shows."""

    event_name = serializers.CharField(source="event.name", read_only=True)
    event_venue = serializers.CharField(source="event.venue", read_only=True)
    event_starts_at = serializers.DateTimeField(source="event.starts_at", read_only=True)

    class Meta(BookingSerializer.Meta):
        fields = BookingSerializer.Meta.fields + [
            "event_name",
            "event_venue",
            "event_starts_at",
        ]
