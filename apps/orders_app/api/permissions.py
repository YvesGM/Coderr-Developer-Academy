"""Permissions for customer creation and provider status updates."""
from apps.users_app.api.permissions import IsBusinessUser, IsCustomerUser
from common.api.permissions import ActionPermission


class OrderPermission(ActionPermission):
    """Only customers create, and assigned providers change order status."""

    owner_field = "business_user_id"
    action_permissions = {
        "create": IsCustomerUser,
        "partial_update": IsBusinessUser,
    }
