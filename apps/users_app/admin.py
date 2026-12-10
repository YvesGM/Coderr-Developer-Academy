"""Expose marketplace profiles in Django's administration."""
from django.contrib import admin

from .models import UserProfile


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    """Allow searching and filtering user profiles."""

    list_display = ("user", "type", "location", "created_at")
    list_filter = ("type",)
    search_fields = ("user__username", "user__email")
    readonly_fields = ("created_at", "uploaded_at")
