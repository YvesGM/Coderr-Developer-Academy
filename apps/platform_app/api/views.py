"""Public marketplace-wide statistics."""
from django.db.models import Avg, Count
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.offers_app.models import Offer
from apps.reviews_app.models import Review
from apps.users_app.models import UserProfile


class BaseInfoView(APIView):
    """Aggregate current database values for the public home page."""

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        """Return counts and the rounded average rating for the platform."""
        stats = Review.objects.aggregate(
            review_count=Count("pk"), average_rating=Avg("rating"),
        )
        return Response({
            "review_count": stats["review_count"],
            "average_rating": round(stats["average_rating"] or 0, 1),
            "business_profile_count": UserProfile.objects.filter(
                type=UserProfile.Type.BUSINESS,
            ).count(),
            "offer_count": Offer.objects.count(),
        })
