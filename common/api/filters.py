"""Shared query validation for list resources."""
from rest_framework import filters


class ValidatedQueryFilter(filters.BaseFilterBackend):
    """Validate filters and apply explicitly configured ORM lookups."""

    query_serializer_class = None
    filter_mapping = {}

    def validated_query(self, request):
        """Validate query parameters while treating empty strings as unset."""
        query = {
            key: value for key, value in request.query_params.items()
            if value != ""
        }
        serializer = self.query_serializer_class(data=query)
        serializer.is_valid(raise_exception=True)
        return serializer.validated_data

    def filter_queryset(self, request, queryset, view):
        """Apply domain-defined ORM lookups to validated parameters."""
        data = self.validated_query(request)
        return queryset.filter(**{
            field: data[key] for key, field in self.filter_mapping.items()
            if key in data
        })
