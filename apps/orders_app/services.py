"""Create immutable purchase terms from the selected offer package."""
from django.db import transaction
from django.shortcuts import get_object_or_404

from apps.offers_app.models import OfferDetail

from .models import Order


@transaction.atomic
def create_order(customer, offer_detail_id):
    """Snapshot all package terms and derive both parties server-side."""
    detail = get_object_or_404(
        OfferDetail.objects.select_related("offer"), pk=offer_detail_id,
    )
    return Order.objects.create(
        customer_user=customer, business_user=detail.offer.user,
        title=detail.title, revisions=detail.revisions,
        delivery_time_in_days=detail.delivery_time_in_days,
        price=detail.price, features=detail.features,
        offer_type=detail.offer_type,
    )
