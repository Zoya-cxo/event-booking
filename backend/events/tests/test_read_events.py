"""Tests for GET /api/events and GET /api/events/<id>."""

from datetime import timedelta

import pytest
from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework.test import APIClient

from events.models import Event

User = get_user_model()

pytestmark = pytest.mark.django_db

URL = "/api/events"


def make_event(code="EV-1", days=10, **changes):
    data = {
        "code": code,
        "name": "Indie Night",
        "venue": "Phoenix Hall",
        "category": "Music",
        "starts_at": timezone.now() + timedelta(days=days),
        "price_paise": 49900,
        "seats_available": 100,
    }
    data.update(changes)
    return Event.objects.create(**data)


@pytest.fixture
def client():
    user = User.objects.create_user(email="user@example.com", password="a-strong-pass-123")
    api_client = APIClient()
    api_client.force_authenticate(user)
    return api_client


def test_list_requires_login():
    assert APIClient().get(URL).status_code == 401


def test_list_shows_upcoming_events_soonest_first(client):
    make_event("LATE", days=20)
    make_event("SOON", days=5)

    response = client.get(URL)

    assert response.status_code == 200
    assert [event["code"] for event in response.data] == ["SOON", "LATE"]


def test_list_hides_events_that_have_started(client):
    make_event("OLD", days=-1)
    make_event("NEW", days=1)

    response = client.get(URL)

    assert [event["code"] for event in response.data] == ["NEW"]


def test_list_still_shows_a_sold_out_event(client):
    make_event("FULL", seats_available=0)

    response = client.get(URL)

    assert [event["code"] for event in response.data] == ["FULL"]


def test_detail_returns_one_event(client):
    event = make_event("EV-9")

    response = client.get(f"{URL}/{event.id}")

    assert response.status_code == 200
    assert response.data["id"] == event.id
    assert response.data["code"] == "EV-9"
    assert response.data["price_paise"] == 49900


def test_detail_of_an_unknown_event_is_404(client):
    assert client.get(f"{URL}/999999").status_code == 404


def test_detail_requires_login():
    event = make_event()

    assert APIClient().get(f"{URL}/{event.id}").status_code == 401
