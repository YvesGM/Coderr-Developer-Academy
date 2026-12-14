"""Order resources and provider-specific status counts."""
from django.db.models import Q
from django.shortcuts import get_object_or_404
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.orders_app.models import Order
from apps.users_app.models import UserProfile

from .permissions import OrderPermission
from .serializers import (
    OrderCreateSerializer,
    OrderSerializer,
    OrderStatusSerializer,
)


class OrderViewSet(viewsets.ModelViewSet):
    """Expose order operations with administrative deletion."""

    queryset = Order.objects.all()
    serializer_class = OrderSerializer
    permission_classes = [OrderPermission]
    pagination_class = None
    http_method_names = ["get", "post", "patch", "delete", "head", "options"]

    def get_queryset(self):
        """Restrict order lists to the authenticated participant."""
        queryset = super().get_queryset()
        if self.action == "list":
            user = self.request.user
            return queryset.filter(
                Q(customer_user=user) | Q(business_user=user),
            )
        return queryset

    def get_serializer_class(self):
        """Select the serializer for the requested action."""
        if self.action == "create":
            return OrderCreateSerializer
        if self.action == "partial_update":
            return OrderStatusSerializer
        return self.serializer_class


class OrderCountView(APIView):
    """Return the count for a verified business user and configured status."""

    permission_classes = [IsAuthenticated]
    order_status = Order.Status.IN_PROGRESS
    response_key = "order_count"

    def get(self, request, business_user_id):
        """Return the configured count for a verified business user."""
        get_object_or_404(
            UserProfile, user_id=business_user_id,
            type=UserProfile.Type.BUSINESS,
        )
        count = Order.objects.filter(
            business_user_id=business_user_id, status=self.order_status,
        ).count()
        return Response({self.response_key: count})


class CompletedOrderCountView(OrderCountView):
    """Reuse the count operation for completed orders."""

    order_status = Order.Status.COMPLETED
    response_key = "completed_order_count"
