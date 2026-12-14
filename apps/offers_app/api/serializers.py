"""Method-specific offer payloads and nested package validation."""
from django.urls import reverse
from rest_framework import serializers

from apps.offers_app.models import (
    MIN_PRICE,
    PRICE_DECIMAL_PLACES,
    PRICE_MAX_DIGITS,
    Offer,
    OfferDetail,
)
from apps.offers_app.services import create_offer, update_offer


class NumericPriceField(serializers.DecimalField):
    """Serialize the offer and order price as a JSON number."""

    def __init__(self, **kwargs):
        """Use the pricing precision shared by offers and orders."""
        super().__init__(
            max_digits=PRICE_MAX_DIGITS, decimal_places=PRICE_DECIMAL_PLACES,
            min_value=MIN_PRICE, coerce_to_string=False, **kwargs,
        )


class OfferDetailSerializer(serializers.ModelSerializer):
    """Full package representation for writes and package retrieval."""

    price = NumericPriceField()
    features = serializers.ListField(child=serializers.CharField())

    class Meta:
        """Declare the explicit model fields for this representation."""
        model = OfferDetail
        fields = [
            "id", "title", "revisions", "delivery_time_in_days",
            "price", "features", "offer_type",
        ]


class OfferWriteSerializer(serializers.ModelSerializer):
    """Create all packages or update existing packages by their type."""

    details = OfferDetailSerializer(many=True)

    class Meta:
        """Declare the explicit model fields for this representation."""
        model = Offer
        fields = ["id", "title", "image", "description", "details"]

    def validate_details(self, details):
        """Require distinct types; creation must have all three."""
        kinds = [detail.get("offer_type") for detail in details]
        expected = set(OfferDetail.Type.values)
        if not kinds or None in kinds or len(kinds) != len(set(kinds)):
            raise serializers.ValidationError("Package types must be unique.")
        if not self.instance and set(kinds) != expected:
            raise serializers.ValidationError(
                "Basic, standard and premium packages are required.",
            )
        return details

    def create(self, validated_data):
        """Create using the authenticated provider, never client input."""
        return create_offer(self.context["request"].user, validated_data)

    def update(self, instance, validated_data):
        """Preserve package IDs and omitted fields."""
        return update_offer(instance, validated_data)


class PackageLinkSerializer(serializers.ModelSerializer):
    """Identify a package and its detail endpoint."""

    url = serializers.SerializerMethodField()

    class Meta:
        """Declare the explicit model fields for this representation."""
        model = OfferDetail
        fields = ["id", "url"]

    def package_path(self, obj):
        """Resolve the shared package route without hardcoded hosts."""
        return reverse("offerdetail-detail", kwargs={"pk": obj.pk})

    def get_url(self, obj):
        """Build the package URL in the required response format."""
        return self.context["request"].build_absolute_uri(
            self.package_path(obj),
        )


class PackageListLinkSerializer(PackageLinkSerializer):
    """Use the API-relative package URL documented for offer lists."""

    def get_url(self, obj):
        """Build the package URL in the required response format."""
        return self.package_path(obj).removeprefix("/api")


class OfferReadSerializer(serializers.ModelSerializer):
    """Read offer metadata and database-aggregated minimums."""

    user = serializers.IntegerField(source="user_id", read_only=True)
    details = PackageLinkSerializer(many=True, read_only=True)
    min_price = NumericPriceField(read_only=True)
    min_delivery_time = serializers.IntegerField(read_only=True)

    class Meta:
        """Declare the explicit model fields for this representation."""
        model = Offer
        fields = [
            "id", "user", "title", "image", "description", "created_at",
            "updated_at", "details", "min_price", "min_delivery_time",
        ]


class UserSummarySerializer(serializers.Serializer):
    """Small embedded creator representation for the offer list."""

    first_name = serializers.CharField()
    last_name = serializers.CharField()
    username = serializers.CharField()


class OfferListSerializer(OfferReadSerializer):
    """Include the creator information required on the offer list."""

    details = PackageListLinkSerializer(many=True, read_only=True)
    user_details = UserSummarySerializer(source="user", read_only=True)

    class Meta(OfferReadSerializer.Meta):
        """Declare the explicit model fields for this representation."""
        fields = OfferReadSerializer.Meta.fields + ["user_details"]
