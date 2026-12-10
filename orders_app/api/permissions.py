"""Permissions for customer creation and provider status updates."""
from rest_framework.permissions import BasePermission

from users_app.api.permissions import IsBusinessUser, IsCustomerUser


class OrderPermission(BasePermission):
    """Restrict the supported actions to the appropriate user roles."""

    def has_permission(self, request, view):
        if view.action == "create":
            return IsCustomerUser().has_permission(request, view)
        if view.action == "partial_update":
            return IsBusinessUser().has_permission(request, view)
        return request.user.is_authenticated

    def has_object_permission(self, request, view, obj):
        return obj.business_user_id == request.user.pk
