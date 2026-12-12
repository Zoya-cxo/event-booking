"""URL routes for bookings. No trailing slash, to match the assignment."""

from django.urls import path

from .views import BookEventView

urlpatterns = [
    path("events/<int:pk>/book", BookEventView.as_view(), name="event-book"),
]
