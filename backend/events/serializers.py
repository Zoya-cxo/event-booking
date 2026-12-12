"""Serializers for the events API."""

from rest_framework import serializers

from config.exceptions import Conflict

from .models import Event


class EventSerializer(serializers.ModelSerializer):
    """Validates and shows an event.

    The code is declared by hand so DRF's built-in unique check (a 400)
    does not run. A clash with an existing code is a conflict (409).
    """

    code = serializers.CharField(max_length=32)

    class Meta:
        model = Event
        fields = [
            "id",
            "code",
            "name",
            "venue",
            "category",
            "starts_at",
            "price_paise",
            "seats_available",
        ]

    def validate_code(self, value):
        # CharField already trims spaces and rejects blanks.
        code = value.upper()
        if Event.objects.filter(code=code).exists():
            raise Conflict("An event with this code already exists.")
        return code
