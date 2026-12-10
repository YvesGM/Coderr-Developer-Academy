"""Authenticated review reads and customer-owned writes."""
from apps.users_app.api.permissions import IsCustomerUser
from common.api.permissions import ActionPermission


class ReviewPermission(ActionPermission):
    """Customers create; only a review's author can update or delete it."""

    owner_field = "reviewer_id"
    action_permissions = {"create": IsCustomerUser}
