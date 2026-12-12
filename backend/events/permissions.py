"""Permissions for the events API."""

from rest_framework import permissions


class IsAdminOrReadOnly(permissions.BasePermission):
    """Logged-in users may read. Only admins (is_staff) may change anything.

    A request without a valid token is refused with 401, and a logged-in
    user who is not an admin is refused with 403 when writing.
    """

    def has_permission(self, request, view):
        user = request.user
        if not (user and user.is_authenticated):
            return False
        return request.method in permissions.SAFE_METHODS or user.is_staff
