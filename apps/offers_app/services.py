"""Atomic nested writes that preserve existing package identifiers."""
from django.db import transaction

from .models import Offer, OfferDetail


@transaction.atomic
def create_offer(user, validated_data):
    """Create the offer and its validated three packages."""
    details = validated_data.pop("details")
    offer = Offer.objects.create(user=user, **validated_data)
    OfferDetail.objects.bulk_create([
        OfferDetail(offer=offer, **detail) for detail in details
    ])
    return offer


def update_package(offer, data):
    """Patch one existing package, matching by immutable offer type."""
    offer_type = data.pop("offer_type")
    detail = offer.details.get(offer_type=offer_type)
    for field, value in data.items():
        setattr(detail, field, value)
    if data:
        detail.save(update_fields=list(data))


@transaction.atomic
def update_offer(offer, validated_data):
    """Update only supplied fields and packages inside one transaction."""
    details = validated_data.pop("details", [])
    for field, value in validated_data.items():
        setattr(offer, field, value)
    offer.save()
    for detail in details:
        update_package(offer, detail)
    return offer
