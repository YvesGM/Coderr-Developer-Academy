"""Role checks and owner-only profile writes."""
from rest_framework.permissions import BasePermission, SAFE_METHODS

from users_app.models import UserProfile


def has_role(user, role):
    """Return whether an authenticated account has the given role."""
    return user.is_authenticated and UserProfile.objects.filter(
        user=user, type=role,
    ).exists()


class IsBusinessUser(BasePermission):
    """Allow only accounts registered as business users."""

    def has_permission(self, request, view):
        return has_role(request.user, UserProfile.Type.BUSINESS)


class IsCustomerUser(BasePermission):
    """Allow only accounts registered as customers."""

    def has_permission(self, request, view):
        return has_role(request.user, UserProfile.Type.CUSTOMER)


class IsProfileOwnerOrReadOnly(BasePermission):
    """Allow authenticated reads; restrict changes to profile owners."""

    def has_object_permission(self, request, view, obj):
        return request.method in SAFE_METHODS or obj.user_id == request.user.pk
