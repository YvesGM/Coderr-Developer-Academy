"""Shared isolated API test fixtures."""
from io import BytesIO
from tempfile import TemporaryDirectory

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from PIL import Image
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from apps.users_app.models import UserProfile


class ApiCase(APITestCase):
    """Provide independent actors and reusable documented requests."""

    def setUp(self):
        """Create independent customer and provider accounts for each test."""
        self.customer = self.actor("customer", "customer")
        self.business = self.actor("business", "business")
        self.other = self.actor("other", "business")

    def actor(self, name, role):
        """Create a marketplace actor with a profile and API token."""
        user = get_user_model().objects.create_user(
            username=name, email=f"{name}@example.test",
            password="Secure-test-246!",
        )
        UserProfile.objects.create(user=user, type=role)
        Token.objects.create(user=user)
        return user

    def authenticate(self, user=None):
        """Set or clear the request authentication token."""
        self.client.credentials(**(
            {"HTTP_AUTHORIZATION": f"Token {user.auth_token.key}"}
            if user else {}
        ))

    def expect_status(self, response, expected):
        """Check status and preserve response details for failed assertions."""
        self.assertEqual(response.status_code, expected, response.data)
        return response

    def upload_test_image(self, url, field):
        """Upload a tiny image using temporary isolated media storage."""
        stream = BytesIO()
        Image.new("RGB", (4, 4)).save(stream, "PNG")
        upload = SimpleUploadedFile(
            f"{field}.png", stream.getvalue(), "image/png",
        )
        with TemporaryDirectory() as media:
            with override_settings(MEDIA_ROOT=media):
                return self.client.patch(
                    url, {field: upload}, format="multipart",
                )

    def package(self, kind, price=100, days=5):
        """Build a valid package payload for the chosen type."""
        return {
            "title": f"{kind} package", "revisions": 0,
            "delivery_time_in_days": days, "price": price,
            "features": ["Implementation"], "offer_type": kind,
        }

    def offer_payload(self):
        """Build a valid offer containing all three package types."""
        return {
            "title": "Python API", "description": "Django integration",
            "details": [
                self.package("basic"), self.package("standard", 200, 7),
                self.package("premium", 300, 10),
            ],
        }

    def create_offer(self):
        """Create an offer through the API as the fixture provider."""
        self.authenticate(self.business)
        response = self.client.post(
            "/api/offers/", self.offer_payload(), format="json",
        )
        self.assertEqual(response.status_code, 201, response.data)
        return response.data

    def create_order(self):
        """Purchase the fixture offer as the customer."""
        offer = self.create_offer()
        self.authenticate(self.customer)
        response = self.client.post("/api/orders/", {
            "offer_detail_id": offer["details"][0]["id"],
        }, format="json")
        self.assertEqual(response.status_code, 201, response.data)
        return response.data

    def create_review(self):
        """Create a review of the fixture provider as the customer."""
        self.authenticate(self.customer)
        response = self.client.post("/api/reviews/", {
            "business_user": self.business.pk, "rating": 4,
            "description": "Good work",
        }, format="json")
        self.assertEqual(response.status_code, 201, response.data)
        return response.data
