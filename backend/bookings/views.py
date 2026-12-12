"""Views for the bookings API."""

from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import BookingSerializer, BookRequestSerializer
from .services import book_event


class BookEventView(APIView):
    """POST /api/events/<id>/book: book tickets for the logged-in user."""

    def post(self, request, pk):
        body = BookRequestSerializer(data=request.data)
        body.is_valid(raise_exception=True)

        booking = book_event(request.user, pk, body.validated_data["tickets"])

        return Response(BookingSerializer(booking).data, status=status.HTTP_201_CREATED)
