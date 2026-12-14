"""Service offerings and the three package variants."""
from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models

PRICE_MAX_DIGITS = 12
PRICE_DECIMAL_PLACES = 2
MIN_PRICE = 0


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
        """Configure the display and default ordering of offers."""

        verbose_name = "offer"
        verbose_name_plural = "offers"
        ordering = ["-updated_at", "-pk"]

    def __str__(self):
        """Return the readable representation used by the admin."""
        return self.title


class OfferDetail(models.Model):
    """One uniquely typed pricing package belonging to an offer."""

    class Type(models.TextChoices):
        """Define the three supported offer package types."""

        BASIC = "basic", "Basic"
        STANDARD = "standard", "Standard"
        PREMIUM = "premium", "Premium"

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
        """Configure the display and default ordering of offer details."""

        verbose_name = "offer detail"
        verbose_name_plural = "offer details"
        ordering = ["pk"]
        constraints = [
            models.UniqueConstraint(
                fields=["offer", "offer_type"],
                name="unique_offer_package_type",
            ),
        ]

    def __str__(self):
        """Return the readable representation used by the admin."""
        return f"{self.offer.title}: {self.offer_type}"
