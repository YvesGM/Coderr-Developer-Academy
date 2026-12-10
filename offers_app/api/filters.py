"""Validate and apply the documented offer list query parameters."""
from rest_framework import filters, serializers


class OfferQuerySerializer(serializers.Serializer):
    """Return 400 for malformed supported query values."""

    creator_id = serializers.IntegerField(min_value=1, required=False)
    min_price = serializers.DecimalField(
        max_digits=12, decimal_places=2, min_value=0, required=False,
    )
    max_delivery_time = serializers.IntegerField(min_value=0, required=False)
    ordering = serializers.ChoiceField(
        choices=["updated_at", "-updated_at", "min_price", "-min_price"],
        required=False,
    )
    search = serializers.CharField(allow_blank=True, required=False)
    page_size = serializers.IntegerField(min_value=1, required=False)


class OfferQueryFilter(filters.BaseFilterBackend):
    """Apply filters to annotated offer minimums, not arbitrary packages."""

    def filter_queryset(self, request, queryset, view):
        query = {
            key: value for key, value in request.query_params.items()
            if value != ""
        }
        serializer = OfferQuerySerializer(data=query)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        mapping = {
            "creator_id": "user_id",
            "min_price": "min_price__gte",
            "max_delivery_time": "min_delivery_time__lte",
        }
        return queryset.filter(**{
            field: data[key] for key, field in mapping.items() if key in data
        })
