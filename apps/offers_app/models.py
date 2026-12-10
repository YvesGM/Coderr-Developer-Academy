"""Service offerings and the three package variants."""
from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models

from common.constants import (
    MIN_PRICE,
    PRICE_DECIMAL_PLACES,
    PRICE_MAX_DIGITS,
    PackageType,
)


class Offer(models.Model):
    """The shared title, image and description of a marketplace offer."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name="offers",
    )
    title = models.CharField(max_length=255)
    image = models.ImageField(upload_to="offers/", null=True, blank=True)
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at", "-pk"]

    def __str__(self):
        return self.title


class OfferDetail(models.Model):
    """One uniquely typed pricing package belonging to an offer."""

    Type = PackageType

    offer = models.ForeignKey(
        Offer, on_delete=models.CASCADE, related_name="details",
    )
    title = models.CharField(max_length=255)
    revisions = models.IntegerField(validators=[MinValueValidator(-1)])
    delivery_time_in_days = models.PositiveIntegerField(
        validators=[MinValueValidator(1)],
    )
    price = models.DecimalField(
        max_digits=PRICE_MAX_DIGITS, decimal_places=PRICE_DECIMAL_PLACES,
        validators=[MinValueValidator(MIN_PRICE)],
    )
    features = models.JSONField(default=list)
    offer_type = models.CharField(max_length=8, choices=Type.choices)

    class Meta:
        ordering = ["pk"]
        constraints = [
            models.UniqueConstraint(
                fields=["offer", "offer_type"],
                name="unique_offer_package_type",
            ),
        ]

    def __str__(self):
        return f"{self.offer.title}: {self.offer_type}"
