"""Small reusable ViewSet behaviors."""


class ListFiltersMixin:
    """Apply query filters to collection reads, not object mutations."""

    def filter_queryset(self, queryset):
        if self.action == "list":
            return super().filter_queryset(queryset)
        return queryset
