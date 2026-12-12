"""URL routes for events. No trailing slash, to match the assignment."""

from django.urls import path

from .views import AddSeatsView, EventDetailView, EventListCreateView, EventSearchView

urlpatterns = [
    path("events", EventListCreateView.as_view(), name="event-list-create"),
    path("events/search", EventSearchView.as_view(), name="event-search"),
    path("events/<int:pk>", EventDetailView.as_view(), name="event-detail"),
    path("events/<int:pk>/add-seats", AddSeatsView.as_view(), name="event-add-seats"),
]
