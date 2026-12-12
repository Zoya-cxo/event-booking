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
