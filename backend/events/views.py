"""Views for the events API."""

from django.utils import timezone
from rest_framework import generics

from .models import Event
from .permissions import IsAdminOrReadOnly
from .serializers import EventSerializer


class EventListCreateView(generics.ListCreateAPIView):
    """GET /api/events lists upcoming events. POST creates one (admin only)."""

    serializer_class = EventSerializer
    permission_classes = [IsAdminOrReadOnly]

    def get_queryset(self):
        # An event that has started is hidden: start time <= now means started.
        return Event.objects.filter(starts_at__gt=timezone.now()).order_by("starts_at")


class EventDetailView(generics.RetrieveAPIView):
    """GET /api/events/<id>: one event."""

    queryset = Event.objects.all()
    serializer_class = EventSerializer
    permission_classes = [IsAdminOrReadOnly]
