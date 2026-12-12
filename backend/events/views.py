"""Views for the events API."""

from rest_framework import generics, permissions

from .serializers import EventSerializer


class EventCreateView(generics.CreateAPIView):
    """POST /api/events: create an event (admin only)."""

    serializer_class = EventSerializer
    permission_classes = [permissions.IsAdminUser]
