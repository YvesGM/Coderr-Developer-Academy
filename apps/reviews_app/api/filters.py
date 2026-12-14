"""Support documented review filters and ordering."""
from rest_framework import serializers

from common.api.filters import ValidatedQueryFilter


class ReviewQuerySerializer(serializers.Serializer):
    """Validate supported provider, reviewer and ordering parameters."""
    business_user_id = serializers.IntegerField(min_value=1, required=False)
    reviewer_id = serializers.IntegerField(min_value=1, required=False)
    ordering = serializers.ChoiceField(
        choices=["updated_at", "-updated_at", "rating", "-rating"],
        required=False,
    )


class ReviewQueryFilter(ValidatedQueryFilter):
    """Filter reviews by their provider or author."""

    query_serializer_class = ReviewQuerySerializer
    filter_mapping = {
        "business_user_id": "business_user_id",
        "reviewer_id": "reviewer_id",
    }
