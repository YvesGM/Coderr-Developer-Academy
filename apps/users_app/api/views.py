"""Authentication endpoints and role-specific profile lists."""
from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.users_app.models import UserProfile
from apps.users_app.services import token_response

from .permissions import IsProfileOwnerOrReadOnly
from .serializers import (
    BusinessProfileSerializer,
    CustomerProfileSerializer,
    LoginSerializer,
    ProfileSerializer,
    RegistrationSerializer,
)


class RegistrationView(APIView):
    """Register a customer or business account."""

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        """Validate registration and return the new account credentials."""
        serializer = RegistrationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return Response(serializer.save(), status=status.HTTP_201_CREATED)


class LoginView(APIView):
    """Authenticate a registered or seeded guest account."""

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        """Validate credentials and return an authentication token."""
        serializer = LoginSerializer(
            data=request.data, context={"request": request},
        )
        serializer.is_valid(raise_exception=True)
        return Response(token_response(serializer.validated_data["user"]))


class ProfileView(generics.RetrieveUpdateAPIView):
    """Read any authenticated profile; update only the caller's own."""

    queryset = UserProfile.objects.select_related("user")
    serializer_class = ProfileSerializer
    permission_classes = [IsAuthenticated & IsProfileOwnerOrReadOnly]
    lookup_field = "user_id"
    lookup_url_kwarg = "pk"
    http_method_names = ["get", "patch", "head", "options"]


class RoleProfilesView(generics.ListAPIView):
    """List authenticated profiles for a configured marketplace role."""

    queryset = UserProfile.objects.select_related("user")
    permission_classes = [IsAuthenticated]
    pagination_class = None
    profile_type = None

    def get_queryset(self):
        """Filter the profile list by its configured marketplace role."""
        return super().get_queryset().filter(type=self.profile_type)


class BusinessProfilesView(RoleProfilesView):
    """List business profiles without pagination."""

    profile_type = UserProfile.Type.BUSINESS
    serializer_class = BusinessProfileSerializer


class CustomerProfilesView(RoleProfilesView):
    """List customer profiles without pagination."""

    profile_type = UserProfile.Type.CUSTOMER
    serializer_class = CustomerProfileSerializer
