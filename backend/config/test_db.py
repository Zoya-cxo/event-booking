"""Smoke test: the app can talk to the configured PostgreSQL database."""

from django.db import connection


def test_database_connection_works(db):
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1")
        assert cursor.fetchone() == (1,)
