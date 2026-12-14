"""Verify the documented local demo setup and its safety guards."""
from io import StringIO

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from apps.offers_app.models import Offer
from apps.users_app.models import UserProfile


@override_settings(DEBUG=True)
class DemoTests(TestCase):
    """Ensure guests can log in and repeated seeding preserves data."""

    def seed(self, **kwargs):
        """Run the demo command without writing output to the terminal."""
        call_command("seed_demo", stdout=StringIO(), **kwargs)

    def test_idempotent_seed_and_login(self):
        """Verify repeatable demo setup and both guest logins."""
        self.seed()
        self.seed()
        self.assertEqual(UserProfile.objects.count(), 2)
        self.assertEqual(Offer.objects.count(), 1)
        client = APIClient()
        for username, password in [
            ("andrey", "asdasd"), ("kevin", "asdasd24"),
        ]:
            response = client.post("/api/login/", {
                "username": username, "password": password,
            })
            self.assertEqual(response.status_code, 200, response.data)

    def test_accounts_only(self):
        """Verify demo users can be seeded without creating an offer."""
        self.seed(accounts_only=True)
        self.assertEqual(UserProfile.objects.count(), 2)
        self.assertFalse(Offer.objects.exists())

    def test_conflicting_account_not_overwritten(self):
        """Verify existing conflicting credentials remain untouched."""
        user = get_user_model().objects.create_user(
            username="andrey", password="Existing-pass-42!",
        )
        with self.assertRaises(CommandError):
            self.seed()
        user.refresh_from_db()
        self.assertTrue(user.check_password("Existing-pass-42!"))

    @override_settings(DEBUG=False)
    def test_production_seed_blocked(self):
        """Verify demo seeding is blocked outside development."""
        with self.assertRaises(CommandError):
            self.seed()
