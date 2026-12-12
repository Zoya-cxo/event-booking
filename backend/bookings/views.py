"""Views for the bookings API."""

from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Booking
from .serializers import BookingSerializer, BookRequestSerializer, MyBookingSerializer
from .services import book_event, cancel_booking


class BookEventView(APIView):
    """POST /api/events/<id>/book: book tickets for the logged-in user."""

    def post(self, request, pk):
        body = BookRequestSerializer(data=request.data)
        body.is_valid(raise_exception=True)

        booking = book_event(request.user, pk, body.validated_data["tickets"])

        return Response(BookingSerializer(booking).data, status=status.HTTP_201_CREATED)


class CancelBookingView(APIView):
    """POST /api/bookings/<id>/cancel: cancel the logged-in user's booking."""

    def post(self, request, pk):
        booking = cancel_booking(request.user, pk)
        return Response(BookingSerializer(booking).data)


class MyBookingsView(generics.ListAPIView):
    """GET /api/bookings/me: the logged-in user's bookings, newest first."""

    serializer_class = MyBookingSerializer

    def get_queryset(self):
        return (
            Booking.objects.filter(user=self.request.user)
            .select_related("event")
            .order_by("-booked_at", "-id")
        )
