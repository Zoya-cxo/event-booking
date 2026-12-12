"""Shared API exceptions."""

from rest_framework import status
from rest_framework.exceptions import APIException


class Conflict(APIException):
    """A valid request that clashes with the current state (HTTP 409)."""

    status_code = status.HTTP_409_CONFLICT
    default_detail = "The request conflicts with the current state."
    default_code = "conflict"
