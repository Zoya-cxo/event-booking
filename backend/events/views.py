"""Views for the events API."""

from django.db.models import ProtectedError
from django.utils import timezone
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from config.exceptions import Conflict

from .filters import EventFilter
from .models import Event
from .permissions import IsAdminOrReadOnly
from .serializers import AddSeatsSerializer, EventSerializer
from .services import add_seats


class EventListCreateView(generics.ListCreateAPIView):
    """GET /api/events lists upcoming events. POST creates one (admin only)."""

    serializer_class = EventSerializer
    permission_classes = [IsAdminOrReadOnly]

    def get_queryset(self):
        # An event that has started is hidden: start time <= now means started.
        return Event.objects.filter(starts_at__gt=timezone.now()).order_by("starts_at")


class EventDetailView(generics.RetrieveUpdateDestroyAPIView):
    """GET /api/events/<id>: one event. PUT and DELETE are admin only."""

    queryset = Event.objects.all()
    serializer_class = EventSerializer
    permission_classes = [IsAdminOrReadOnly]

    def perform_destroy(self, instance):
        # Bookings, even cancelled ones, are history, so the database refuses
        # to delete an event that has any. That refusal is a 409.
        try:
            instance.delete()
        except ProtectedError:
            raise Conflict("This event has bookings and cannot be deleted.")


class AddSeatsView(APIView):
    """POST /api/events/<id>/add-seats: add seats to an event (admin only)."""

    permission_classes = [permissions.IsAdminUser]

    def post(self, request, pk):
        body = AddSeatsSerializer(data=request.data)
        body.is_valid(raise_exception=True)

        event = add_seats(pk, body.validated_data["seats"])

        return Response(EventSerializer(event).data)


class EventSearchView(generics.ListAPIView):
    """GET /api/events/search: upcoming events narrowed by optional filters."""

    serializer_class = EventSerializer
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [DjangoFilterBackend]
    filterset_class = EventFilter

    def get_queryset(self):
        # Same rule as the plain list: an event that has started is hidden.
        return Event.objects.filter(starts_at__gt=timezone.now()).order_by("starts_at")
