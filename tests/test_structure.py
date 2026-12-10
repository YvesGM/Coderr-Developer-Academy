"""Guard the migration identities of the reorganized domain packages."""
from django.apps import apps
from django.test import SimpleTestCase

from apps.offers_app.models import Offer, OfferDetail
from apps.orders_app.models import Order
from apps.reviews_app.models import Review
from apps.users_app.models import UserProfile


class StructureTests(SimpleTestCase):
    """Keep the original app labels and database table names stable."""

    def test_app_labels(self):
        for label in (
            "users_app", "offers_app", "orders_app", "reviews_app",
            "platform_app",
        ):
            self.assertEqual(apps.get_app_config(label).name, f"apps.{label}")

    def test_model_tables(self):
        for model, table in (
            (UserProfile, "users_app_userprofile"),
            (Offer, "offers_app_offer"),
            (OfferDetail, "offers_app_offerdetail"),
            (Order, "orders_app_order"),
            (Review, "reviews_app_review"),
        ):
            self.assertEqual(model._meta.db_table, table)
