"""URL routes for events. No trailing slash, to match the assignment."""

from django.urls import path

from .views import EventDetailView, EventListCreateView

urlpatterns = [
    path("events", EventListCreateView.as_view(), name="event-list-create"),
    path("events/<int:pk>", EventDetailView.as_view(), name="event-detail"),
]
