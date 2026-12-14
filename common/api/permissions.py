"""Reusable role-independent ownership and action permission rules."""
from rest_framework.permissions import SAFE_METHODS, BasePermission


class OwnerPermission(BasePermission):
    """Allow safe reads and require the configured owner for writes."""

    owner_field = "user_id"

    def has_object_permission(self, request, view, obj):
        """Allow reads and restrict mutations to the configured owner."""
        return (
            request.method in SAFE_METHODS
            or getattr(obj, self.owner_field) == request.user.pk
        )


class ActionPermission(OwnerPermission):
    """Apply domain-provided role policies to specific ViewSet actions."""

    action_permissions = {}
    public_actions = ()

    def has_permission(self, request, view):
        """Apply public-action exceptions and authenticated role checks."""
        if view.action in self.public_actions:
            return True
        if not request.user.is_authenticated:
            return False
        permission = self.action_permissions.get(view.action)
        return permission is None or permission().has_permission(request, view)
