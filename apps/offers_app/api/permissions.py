"""Marketplace offer permissions based on action and ownership."""
from apps.users_app.api.permissions import IsBusinessUser
from common.api.permissions import ActionPermission


class OfferPermission(ActionPermission):
    """Public list, authenticated detail, business-only creation."""

    public_actions = ("list",)
    action_permissions = {"create": IsBusinessUser}
