"""Concurrency tests: simultaneous bookings must never oversell an event."""

import threading
from collections import Counter

import pytest
from django.contrib.auth import get_user_model
from django.db import connection

from bookings.models import Booking
from bookings.services import book_event
from bookings.tests.helpers import make_event
from config.exceptions import Conflict

User = get_user_model()

# transaction=True: the threads use their own database connections, so the
# test data must really be committed, not wrapped in the test's transaction.
pytestmark = pytest.mark.django_db(transaction=True)


def book_at_the_same_time(user, event, attempts):
    """Start `attempts` threads that each book 1 ticket at the same moment.

    Returns what each thread got: "booked", "full", or the unexpected error.
    """
    barrier = threading.Barrier(attempts)
    outcomes = []

    def attempt():
        try:
            barrier.wait(timeout=10)
            book_event(user, event.id, 1)
            outcomes.append("booked")
        except Conflict:
            outcomes.append("full")
        except Exception as error:
            outcomes.append(repr(error))
        finally:
            # Each thread has its own connection. Close it so it does not leak.
            connection.close()

    threads = [threading.Thread(target=attempt) for _ in range(attempts)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    return outcomes


def test_only_one_of_five_people_gets_the_last_seat():
    user = User.objects.create_user(email="user@example.com", password="a-strong-pass-123")
    event = make_event(seats_available=1)

    outcomes = book_at_the_same_time(user, event, attempts=5)

    assert Counter(outcomes) == {"booked": 1, "full": 4}
    event.refresh_from_db()
    assert event.seats_available == 0
    assert Booking.objects.filter(event=event).count() == 1


def test_eight_people_for_three_seats_book_exactly_three():
    user = User.objects.create_user(email="user@example.com", password="a-strong-pass-123")
    event = make_event(seats_available=3)

    outcomes = book_at_the_same_time(user, event, attempts=8)

    assert Counter(outcomes) == {"booked": 3, "full": 5}
    event.refresh_from_db()
    assert event.seats_available == 0
    assert Booking.objects.filter(event=event).count() == 3
