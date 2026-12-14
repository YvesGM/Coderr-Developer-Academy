"""Admin access to order snapshots."""
from django.contrib import admin

from .models import Order


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    """Inspect orders and manage their status or administrative removal."""

    list_display = ("id", "title", "customer_user", "business_user", "status")
    list_filter = ("status", "offer_type")
    search_fields = (
        "title", "customer_user__username", "business_user__username",
    )
    readonly_fields = (
        "customer_user", "business_user", "title", "revisions",
        "delivery_time_in_days", "price", "features", "offer_type",
        "created_at", "updated_at",
    )

    def has_add_permission(self, request):
        """Orders must be created from a selected offer package."""
        return False
