"""Role checks and owner-only profile writes."""
from rest_framework.permissions import BasePermission

from apps.users_app.models import UserProfile
from common.api.permissions import OwnerPermission


def has_role(user, role):
    """Return whether an authenticated account has the given role."""
    return user.is_authenticated and UserProfile.objects.filter(
        user=user, type=role,
    ).exists()


class IsBusinessUser(BasePermission):
    """Allow only accounts registered as business users."""

    def has_permission(self, request, view):
        """Require the business profile type."""
        return has_role(request.user, UserProfile.Type.BUSINESS)


class IsCustomerUser(BasePermission):
    """Allow only accounts registered as customers."""

    def has_permission(self, request, view):
        """Require the customer profile type."""
        return has_role(request.user, UserProfile.Type.CUSTOMER)


class IsProfileOwnerOrReadOnly(OwnerPermission):
    """Allow authenticated reads; restrict changes to profile owners."""
