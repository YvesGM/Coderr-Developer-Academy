"""Marketplace offer permissions based on the action and ownership."""
from rest_framework.permissions import BasePermission, SAFE_METHODS

from users_app.api.permissions import IsBusinessUser


class OfferPermission(BasePermission):
    """Public list, authenticated detail, business-only creation."""

    def has_permission(self, request, view):
        if view.action == "list":
            return True
        if view.action == "create":
            return IsBusinessUser().has_permission(request, view)
        return request.user.is_authenticated

    def has_object_permission(self, request, view, obj):
        return request.method in SAFE_METHODS or obj.user_id == request.user.pk
