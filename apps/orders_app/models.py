"""Persistent order snapshots and provider-managed state."""
from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models

from apps.offers_app.models import (
    PRICE_DECIMAL_PLACES,
    PRICE_MAX_DIGITS,
    OfferDetail,
)


class Order(models.Model):
    """Record purchased terms independently of future offer modifications."""

    class Status(models.TextChoices):
        """Define the supported order lifecycle states."""

        IN_PROGRESS = "in_progress", "In progress"
        COMPLETED = "completed", "Completed"
        CANCELLED = "cancelled", "Cancelled"

    customer_user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name="customer_orders",
    )
    business_user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name="business_orders",
    )
    title = models.CharField(max_length=255)
    revisions = models.IntegerField(validators=[MinValueValidator(-1)])
    delivery_time_in_days = models.PositiveIntegerField()
    price = models.DecimalField(
        max_digits=PRICE_MAX_DIGITS, decimal_places=PRICE_DECIMAL_PLACES,
    )
    features = models.JSONField(default=list)
    offer_type = models.CharField(
        max_length=8, choices=OfferDetail.Type.choices,
    )
    status = models.CharField(
        max_length=11, choices=Status.choices, default=Status.IN_PROGRESS,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        """Configure the display and default ordering of orders."""

        verbose_name = "order"
        verbose_name_plural = "orders"
        ordering = ["-created_at", "-pk"]

    def __str__(self):
        """Return the readable representation used by the admin."""
        return f"Order #{self.pk}: {self.title}"
