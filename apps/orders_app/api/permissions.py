"""Permissions for ordering, status changes and administrative deletion."""
from rest_framework.permissions import BasePermission

from apps.users_app.api.permissions import IsBusinessUser, IsCustomerUser
from common.api.permissions import ActionPermission


class CanDeleteOrder(BasePermission):
    """Require a staff account with Django's order deletion permission."""

    def has_permission(self, request, view):
        """Authorize staff explicitly allowed to delete order records."""
        user = request.user
        return (
            user.is_authenticated
            and user.is_staff
            and user.has_perm("orders_app.delete_order")
        )


class OrderPermission(ActionPermission):
    """Restrict order operations to their authorized marketplace actors."""

    owner_field = "business_user_id"
    action_permissions = {
        "create": IsCustomerUser,
        "partial_update": IsBusinessUser,
        "destroy": CanDeleteOrder,
    }

    def has_object_permission(self, request, view, obj):
        """Allow authorized staff deletion; retain provider-only updates."""
        if view.action == "destroy":
            return CanDeleteOrder().has_permission(request, view)
        return super().has_object_permission(request, view, obj)
