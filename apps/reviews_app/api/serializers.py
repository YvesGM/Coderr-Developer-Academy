"""Validate provider targets, rating ranges and author-only updates."""
from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from rest_framework import serializers

from apps.reviews_app.models import Review
from apps.users_app.models import UserProfile
from common.api.fields import StrictFieldsMixin


class ReviewSerializer(serializers.ModelSerializer):
    """Accept a valid provider and one review per customer-provider pair."""

    business_user = serializers.PrimaryKeyRelatedField(
        queryset=get_user_model().objects.filter(
            profile__type=UserProfile.Type.BUSINESS,
        ),
    )
    reviewer = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        """Declare the full review response and read-only timestamps."""
        model = Review
        fields = [
            "id", "business_user", "reviewer", "rating", "description",
            "created_at", "updated_at",
        ]
        read_only_fields = ["created_at", "updated_at"]

    def validate_business_user(self, user):
        """Reject a second review of the same provider by this customer."""
        reviewer = self.context["request"].user
        if Review.objects.filter(
            business_user=user, reviewer=reviewer,
        ).exists():
            raise serializers.ValidationError(
                "You have already reviewed this provider.",
            )
        return user

    def create(self, validated_data):
        """Also handle duplicates rejected by the database constraint."""
        try:
            with transaction.atomic():
                return Review.objects.create(
                    reviewer=self.context["request"].user, **validated_data,
                )
        except IntegrityError as exc:
            raise serializers.ValidationError({
                "business_user": ["You have already reviewed this provider."],
            }) from exc


class ReviewUpdateSerializer(StrictFieldsMixin, serializers.ModelSerializer):
    """Only rating and description are writable after creation."""

    class Meta:
        """Limit changes to the rating and description."""
        model = Review
        fields = ["rating", "description"]

    def to_representation(self, instance):
        """Return the complete review after a partial update."""
        return ReviewSerializer(instance, context=self.context).data
