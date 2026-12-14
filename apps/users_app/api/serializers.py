"""Registration, login and profile representations."""
from django.contrib.auth import authenticate, get_user_model
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.validators import UnicodeUsernameValidator
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers
from rest_framework.validators import UniqueValidator

from apps.users_app.models import UserProfile
from apps.users_app.services import register_user, update_profile
from common.api.fields import StrictFieldsMixin

User = get_user_model()


class RegistrationSerializer(StrictFieldsMixin, serializers.Serializer):
    """Validate the documented five registration fields."""

    username = serializers.CharField(
        max_length=150, validators=[
            UnicodeUsernameValidator(),
            UniqueValidator(queryset=User.objects.all()),
        ],
    )
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, trim_whitespace=False)
    repeated_password = serializers.CharField(
        write_only=True, trim_whitespace=False,
    )
    type = serializers.ChoiceField(choices=UserProfile.Type.choices)

    def validate(self, attrs):
        """Check matching passwords and Django's configured validators."""
        if attrs["password"] != attrs["repeated_password"]:
            raise serializers.ValidationError({
                "repeated_password": ["Passwords do not match."],
            })
        candidate = User(username=attrs["username"], email=attrs["email"])
        try:
            validate_password(attrs["password"], candidate)
        except DjangoValidationError as exc:
            raise serializers.ValidationError({
                "password": exc.messages,
            }) from exc
        return attrs

    def create(self, validated_data):
        """Delegate atomic registration to the account service."""
        validated_data.pop("repeated_password")
        return register_user(**validated_data)


class LoginSerializer(StrictFieldsMixin, serializers.Serializer):
    """Authenticate with the username and password used by the frontend."""

    username = serializers.CharField()
    password = serializers.CharField(write_only=True, trim_whitespace=False)

    def validate(self, attrs):
        """Return the authenticated user or a documented 400 error."""
        user = authenticate(
            request=self.context.get("request"), **attrs,
        )
        if user is None or not UserProfile.objects.filter(user=user).exists():
            raise serializers.ValidationError("Invalid marketplace login.")
        attrs["user"] = user
        return attrs


class ProfileSerializer(serializers.ModelSerializer):
    """Represent a profile using the user's primary key."""

    user = serializers.IntegerField(source="user_id", read_only=True)
    username = serializers.CharField(source="user.username", read_only=True)
    first_name = serializers.CharField(
        source="user.first_name", max_length=150,
        allow_blank=True, required=False,
    )
    last_name = serializers.CharField(
        source="user.last_name", max_length=150,
        allow_blank=True, required=False,
    )
    email = serializers.EmailField(source="user.email", required=False)

    class Meta:
        """Declare the full profile response and read-only fields."""
        model = UserProfile
        fields = [
            "user", "username", "first_name", "last_name", "file",
            "location", "tel", "description", "working_hours", "type",
            "email", "created_at",
        ]
        read_only_fields = ["type", "created_at"]

    def update(self, instance, validated_data):
        """Persist account and profile fields together."""
        return update_profile(instance, validated_data)


class BusinessProfileSerializer(ProfileSerializer):
    """Return the documented business profile list shape."""

    class Meta(ProfileSerializer.Meta):
        """Declare the business-profile list response fields."""
        fields = [
            "user", "username", "first_name", "last_name", "file",
            "location", "tel", "description", "working_hours", "type",
        ]


class CustomerProfileSerializer(ProfileSerializer):
    """Return the documented customer profile list shape."""

    class Meta(ProfileSerializer.Meta):
        """Declare the customer-profile list response fields."""
        fields = [
            "user", "username", "first_name", "last_name",
            "file", "uploaded_at", "type",
        ]
