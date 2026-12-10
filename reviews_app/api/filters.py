"""Support documented review filters and ordering."""
from rest_framework import filters, serializers


class ReviewQuerySerializer(serializers.Serializer):
    business_user_id = serializers.IntegerField(min_value=1, required=False)
    reviewer_id = serializers.IntegerField(min_value=1, required=False)
    ordering = serializers.ChoiceField(
        choices=["updated_at", "-updated_at", "rating", "-rating"],
        required=False,
    )


class ReviewQueryFilter(filters.BaseFilterBackend):
    def filter_queryset(self, request, queryset, view):
        serializer = ReviewQuerySerializer(data=request.query_params)
        serializer.is_valid(raise_exception=True)
        return queryset.filter(**{
            key: value for key, value in serializer.validated_data.items()
            if key != "ordering"
        })
