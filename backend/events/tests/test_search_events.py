"""Tests for GET /api/events/search: filter the upcoming events."""

from datetime import timedelta, timezone as dt_timezone

import pytest
from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework.test import APIClient

from events.models import Event

User = get_user_model()

pytestmark = pytest.mark.django_db

URL = "/api/events/search"


def make_event(code, days=10, **changes):
    data = {
        "code": code,
        "name": "Indie Night",
        "venue": "Phoenix Hall",
        "category": "Concert",
        "starts_at": timezone.now() + timedelta(days=days),
        "price_paise": 50000,
        "seats_available": 100,
    }
    data.update(changes)
    return Event.objects.create(**data)


def day(event):
    return event.starts_at.astimezone(dt_timezone.utc).date().isoformat()


def codes(response):
    return [event["code"] for event in response.data]


@pytest.fixture
def client():
    user = User.objects.create_user(email="user@example.com", password="a-strong-pass-123")
    api_client = APIClient()
    api_client.force_authenticate(user)
    return api_client


def test_search_requires_login():
    assert APIClient().get(URL).status_code == 401


def test_no_filters_returns_upcoming_events_soonest_first(client):
    make_event("LATE", days=20)
    make_event("SOON", days=5)
    make_event("OLD", days=-1)

    response = client.get(URL)

    assert response.status_code == 200
    assert codes(response) == ["SOON", "LATE"]


def test_name_matches_part_of_the_name_ignoring_case(client):
    make_event("A", name="Indie Night")
    make_event("B", name="Jazz Evening")

    assert codes(client.get(URL, {"name": "indie"})) == ["A"]


def test_venue_matches_part_of_the_venue_ignoring_case(client):
    make_event("A", venue="Phoenix Hall")
    make_event("B", venue="Blue Room")

    assert codes(client.get(URL, {"venue": "BLUE"})) == ["B"]


def test_category_matches_ignoring_case(client):
    make_event("A", category="Concert")
    make_event("B", category="Sports")

    assert codes(client.get(URL, {"category": "sports"})) == ["B"]


def test_price_range_is_inclusive(client):
    make_event("CHEAP", days=5, price_paise=10000)
    make_event("MID", days=6, price_paise=50000)
    make_event("PRICEY", days=7, price_paise=90000)

    response = client.get(URL, {"min_price": 10000, "max_price": 50000})

    assert codes(response) == ["CHEAP", "MID"]


def test_date_range_is_inclusive_of_the_whole_day(client):
    make_event("EARLY", days=5)
    target = make_event("TARGET", days=10)
    make_event("LATE", days=20)

    response = client.get(URL, {"date_from": day(target), "date_to": day(target)})

    assert codes(response) == ["TARGET"]


def test_filters_combine(client):
    make_event("A", name="Indie Night", category="Concert", price_paise=20000)
    make_event("B", name="Indie Night", category="Sports", price_paise=20000)
    make_event("C", name="Indie Night", category="Concert", price_paise=90000)

    response = client.get(URL, {"name": "indie", "category": "concert", "max_price": 50000})

    assert codes(response) == ["A"]


def test_no_match_is_an_empty_list(client):
    make_event("A")

    response = client.get(URL, {"name": "zzz"})

    assert response.status_code == 200
    assert response.data == []


@pytest.mark.parametrize(
    "params",
    [{"min_price": "abc"}, {"max_price": "abc"}, {"date_from": "not-a-date"}, {"date_to": "31/12/2026"}],
    ids=["min-price", "max-price", "date-from", "date-to"],
)
def test_bad_filter_values_are_400(client, params):
    assert client.get(URL, params).status_code == 400
