"""Serializers for the events API."""

from rest_framework import serializers

from config.exceptions import Conflict

from .models import Event


class EventSerializer(serializers.ModelSerializer):
    """Validates and shows an event.

    The code is declared by hand so DRF's built-in unique check (a 400)
    does not run. A clash with another event's code is a conflict (409).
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

    def get_fields(self):
        fields = super().get_fields()
        if self.instance is not None:
            # Seats are set when an event is created. After that they only
            # change through booking, cancelling and add-seats, so an update
            # ignores the field (like registration ignores is_staff).
            fields["seats_available"].read_only = True
            fields["seats_available"].required = False
        return fields

    def validate_code(self, value):
        # CharField already trims spaces and rejects blanks.
        code = value.upper()
        clashes = Event.objects.filter(code=code)
        if self.instance is not None:
            clashes = clashes.exclude(pk=self.instance.pk)
        if clashes.exists():
            raise Conflict("An event with this code already exists.")
        return code


class AddSeatsSerializer(serializers.Serializer):
    """The body of an add-seats request: a whole number from 1 to 1,000,000."""

    seats = serializers.IntegerField(min_value=1, max_value=1_000_000)
