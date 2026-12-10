"""Account creation and coordinated profile updates."""
from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.utils import timezone
from rest_framework import serializers
from rest_framework.authtoken.models import Token

from .models import UserProfile


def token_response(user):
    """Return the documented login and registration response."""
    token, _ = Token.objects.get_or_create(user=user)
    return {
        "token": token.key,
        "username": user.username,
        "email": user.email,
        "user_id": user.pk,
    }


@transaction.atomic
def register_user(username, email, password, type):
    """Create the user, profile and token as a single transaction."""
    try:
        user = get_user_model().objects.create_user(
            username=username, email=email, password=password,
        )
    except IntegrityError as exc:
        raise serializers.ValidationError({
            "username": ["A user with that username already exists."],
        }) from exc
    UserProfile.objects.create(user=user, type=type)
    return token_response(user)


@transaction.atomic
def update_profile(profile, validated_data):
    """Update profile and account fields without duplicating user data."""
    user_data = validated_data.pop("user", {})
    for name, value in user_data.items():
        setattr(profile.user, name, value)
    if user_data:
        profile.user.save(update_fields=list(user_data))
    if "file" in validated_data:
        validated_data["uploaded_at"] = timezone.now()
    for name, value in validated_data.items():
        setattr(profile, name, value)
    profile.save()
    return profile
