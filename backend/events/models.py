"""Event model."""

from django.db import models


class Event(models.Model):
    """A bookable event. Money is whole paise and times are stored in UTC."""

    code = models.CharField(max_length=32, unique=True)
    name = models.CharField(max_length=200)
    venue = models.CharField(max_length=200)
    category = models.CharField(max_length=100)
    starts_at = models.DateTimeField()
    price_paise = models.PositiveIntegerField()
    seats_available = models.PositiveIntegerField()
