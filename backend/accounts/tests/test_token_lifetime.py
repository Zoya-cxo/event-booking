import pytest
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import AccessToken

pytestmark = pytest.mark.django_db


def test_access_token_lasts_eight_hours():
    client = APIClient()
    credentials = {"email": "a@example.com", "password": "s3cret-pass-2026"}
    client.post("/api/auth/register", credentials, format="json")

    response = client.post("/api/auth/login", credentials, format="json")

    token = AccessToken(response.data["access"])
    assert token["exp"] - token["iat"] == 8 * 60 * 60
