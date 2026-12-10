"""Review collection and author-only partial updates and deletion."""
from rest_framework import filters, mixins, viewsets

from reviews_app.models import Review

from .filters import ReviewQueryFilter
from .permissions import ReviewPermission
from .serializers import ReviewSerializer, ReviewUpdateSerializer


class ReviewViewSet(
    mixins.ListModelMixin, mixins.CreateModelMixin, mixins.UpdateModelMixin,
    mixins.DestroyModelMixin, viewsets.GenericViewSet,
):
    """Expose exactly the four documented review operations."""

    queryset = Review.objects.all()
    serializer_class = ReviewSerializer
    permission_classes = [ReviewPermission]
    pagination_class = None
    filter_backends = [ReviewQueryFilter, filters.OrderingFilter]
    ordering_fields = ["updated_at", "rating"]
    ordering = ["-updated_at", "-pk"]
    http_method_names = ["get", "post", "patch", "delete", "head", "options"]

    def get_serializer_class(self):
        if self.action == "partial_update":
            return ReviewUpdateSerializer
        return self.serializer_class

    def filter_queryset(self, queryset):
        if self.action == "list":
            return super().filter_queryset(queryset)
        return queryset
