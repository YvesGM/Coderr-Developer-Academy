"""Shared serialization fields and validation for the API contract."""
from rest_framework import serializers


class StrictFieldsMixin:
    """Reject input keys that are not declared writable."""

    def to_internal_value(self, data):
        allowed = {
            name for name, field in self.fields.items() if not field.read_only
        }
        unknown = set(data) - allowed if hasattr(data, "keys") else set()
        if unknown:
            raise serializers.ValidationError({
                name: ["This field is not writable."]
                for name in sorted(unknown)
            })
        return super().to_internal_value(data)


class NumericPriceField(serializers.DecimalField):
    """Emit numeric amounts rather than DRF's default decimal strings."""

    def __init__(self, **kwargs):
        super().__init__(
            max_digits=12, decimal_places=2, min_value=0,
            coerce_to_string=False, **kwargs,
        )
