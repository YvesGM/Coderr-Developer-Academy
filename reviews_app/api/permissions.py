"""Authenticated review reads and customer-owned writes."""
from rest_framework.permissions import BasePermission, SAFE_METHODS

from users_app.api.permissions import IsCustomerUser


class ReviewPermission(BasePermission):
    """Customers create; only a review's author can update or delete it."""

    def has_permission(self, request, view):
        if view.action == "create":
            return IsCustomerUser().has_permission(request, view)
        return request.user.is_authenticated

    def has_object_permission(self, request, view, obj):
        return (
            request.method in SAFE_METHODS
            or obj.reviewer_id == request.user.pk
        )
