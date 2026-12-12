"""Tests for the create_admin management command."""

import pytest
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import CommandError

User = get_user_model()

pytestmark = pytest.mark.django_db

PASSWORD = "a-strong-pass-123"


def run(**options):
    call_command("create_admin", **options)


def test_creates_a_new_admin():
    run(email="admin@example.com", password=PASSWORD)

    admin = User.objects.get(email="admin@example.com")
    assert admin.is_staff
    assert admin.is_active
    assert admin.check_password(PASSWORD)


def test_cleans_the_email_like_every_other_path():
    run(email="  ADMIN@Example.com ", password=PASSWORD)

    assert User.objects.filter(email="admin@example.com", is_staff=True).exists()


def test_promotes_an_existing_user_without_changing_their_password():
    User.objects.create_user(email="alice@example.com", password="original-pass-1")

    run(email="ALICE@example.com")

    alice = User.objects.get(email="alice@example.com")
    assert alice.is_staff
    assert alice.check_password("original-pass-1")
    assert User.objects.count() == 1


def test_requires_a_password_for_a_new_admin():
    with pytest.raises(CommandError, match="password"):
        run(email="admin@example.com")

    assert User.objects.count() == 0


def test_rejects_a_weak_password():
    with pytest.raises(CommandError, match="password"):
        run(email="admin@example.com", password="12345678")

    assert User.objects.count() == 0


def test_rejects_an_invalid_email():
    with pytest.raises(CommandError, match="email"):
        run(email="not-an-email", password=PASSWORD)

    assert User.objects.count() == 0


def test_requires_an_email():
    with pytest.raises(CommandError, match="email"):
        run()
