"""Shared marketplace pricing and package definitions."""
from django.db import models

PRICE_MAX_DIGITS = 12
PRICE_DECIMAL_PLACES = 2
MIN_PRICE = 0


class PackageType(models.TextChoices):
    """The three marketplace package variants."""

    BASIC = "basic", "Basic"
    STANDARD = "standard", "Standard"
    PREMIUM = "premium", "Premium"
