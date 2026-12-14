"""Order snapshots, creation input and strict status-only updates."""
from rest_framework import serializers

from apps.offers_app.api.serializers import NumericPriceField
from apps.orders_app.models import Order
from apps.orders_app.services import create_order
from common.api.fields import StrictFieldsMixin


class OrderSerializer(serializers.ModelSerializer):
    """Represent the complete immutable purchase and its current status."""

    price = NumericPriceField(read_only=True)

    class Meta:
        """Declare the explicit model fields for this representation."""
        model = Order
        fields = [
            "id", "customer_user", "business_user", "title", "revisions",
            "delivery_time_in_days", "price", "features", "offer_type",
            "status", "created_at", "updated_at",
        ]
        read_only_fields = fields


class OrderCreateSerializer(StrictFieldsMixin, serializers.Serializer):
    """Accept only the identifier of an existing package."""

    offer_detail_id = serializers.IntegerField(min_value=1)

    def create(self, validated_data):
        """Create the order from the selected package and customer."""
        return create_order(
            self.context["request"].user, validated_data["offer_detail_id"],
        )

    def to_representation(self, instance):
        """Return the full documented order response."""
        return OrderSerializer(instance, context=self.context).data


class OrderStatusSerializer(StrictFieldsMixin, serializers.ModelSerializer):
    """Allow only a valid status change, not changes to purchased terms."""

    class Meta:
        """Declare the explicit model fields for this representation."""
        model = Order
        fields = ["status"]

    def validate(self, attrs):
        """Require a status value for the partial update."""
        if "status" not in attrs:
            raise serializers.ValidationError({
                "status": ["This field is required."],
            })
        return attrs

    def to_representation(self, instance):
        """Return the full documented order response."""
        return OrderSerializer(instance, context=self.context).data
