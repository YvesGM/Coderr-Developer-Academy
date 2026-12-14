"""Account profile data for Coderr's two user roles."""
from django.conf import settings
from django.db import models


class UserProfile(models.Model):
    """Store marketplace-specific data separately from Django's user."""

    class Type(models.TextChoices):
        """Define the two supported marketplace roles."""

        CUSTOMER = "customer", "Customer"
        BUSINESS = "business", "Business"

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name="profile",
    )
    type = models.CharField(max_length=8, choices=Type.choices)
    file = models.ImageField(upload_to="profiles/", blank=True, null=True)
    location = models.CharField(max_length=255, blank=True)
    tel = models.CharField(max_length=64, blank=True)
    description = models.TextField(blank=True)
    working_hours = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    uploaded_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        """Configure the display and default ordering of user profiles."""

        verbose_name = "user profile"
        verbose_name_plural = "user profiles"
        ordering = ["user_id"]

    def __str__(self):
        """Show the account and marketplace role in admin."""
        return f"{self.user.username} ({self.type})"
