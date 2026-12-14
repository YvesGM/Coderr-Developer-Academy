"""Manage offers and their packages in the Django admin."""
from django.contrib import admin

from .models import Offer, OfferDetail


class OfferDetailInline(admin.TabularInline):
    """Require the three package variants within the offer form."""

    model = OfferDetail
    extra = 0
    min_num = 3
    max_num = 3

    def get_formset(self, request, obj=None, **kwargs):
        """Enforce exactly three package forms when editing offers."""
        kwargs.update(validate_min=True, validate_max=True)
        return super().get_formset(request, obj, **kwargs)


@admin.register(Offer)
class OfferAdmin(admin.ModelAdmin):
    """Expose offers and the associated package formset."""

    list_display = ("title", "user", "created_at", "updated_at")
    search_fields = ("title", "user__username")
    inlines = [OfferDetailInline]
