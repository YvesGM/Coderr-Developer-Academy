"""Offer CRUD and authenticated package retrieval."""
from django.db.models import Min
from rest_framework import filters, generics, viewsets
from rest_framework.permissions import IsAuthenticated

from apps.offers_app.models import Offer, OfferDetail
from common.api.mixins import ListFiltersMixin

from .filters import OfferQueryFilter
from .pagination import OfferPagination
from .permissions import OfferPermission
from .serializers import (
    OfferDetailSerializer,
    OfferListSerializer,
    OfferReadSerializer,
    OfferWriteSerializer,
)


class OfferViewSet(ListFiltersMixin, viewsets.ModelViewSet):
    """Apply action-specific serializers and the documented access policy."""

    queryset = Offer.objects.select_related("user").prefetch_related(
        "details",
    ).annotate(
        min_price=Min("details__price"),
        min_delivery_time=Min("details__delivery_time_in_days"),
    )
    serializer_class = OfferReadSerializer
    permission_classes = [OfferPermission]
    pagination_class = OfferPagination
    filter_backends = [
        OfferQueryFilter, filters.SearchFilter, filters.OrderingFilter,
    ]
    search_fields = ["title", "description"]
    ordering_fields = ["updated_at", "min_price"]
    ordering = ["-updated_at", "-pk"]
    http_method_names = ["get", "post", "patch", "delete", "head", "options"]

    def get_serializer_class(self):
        """Select the documented list, read or write representation."""
        if self.action in ("create", "partial_update"):
            return OfferWriteSerializer
        if self.action == "list":
            return OfferListSerializer
        return self.serializer_class

    def get_authenticators(self):
        """Public listing does not require or validate a session token."""
        method = getattr(getattr(self, "request", None), "method", "")
        actions = getattr(self, "action_map", {})
        if actions.get(method.lower()) == "list":
            return []
        return super().get_authenticators()


class OfferDetailView(generics.RetrieveAPIView):
    """Retrieve a complete pricing package for an authenticated account."""

    queryset = OfferDetail.objects.all()
    serializer_class = OfferDetailSerializer
    permission_classes = [IsAuthenticated]
