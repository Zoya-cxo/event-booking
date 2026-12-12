"""URL routes for bookings. No trailing slash, to match the assignment."""

from django.urls import path

from .views import BookEventView, CancelBookingView, MyBookingsView

urlpatterns = [
    path("events/<int:pk>/book", BookEventView.as_view(), name="event-book"),
    path("bookings/me", MyBookingsView.as_view(), name="my-bookings"),
    path("bookings/<int:pk>/cancel", CancelBookingView.as_view(), name="booking-cancel"),
]
