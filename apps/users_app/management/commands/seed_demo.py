"""Create the two public Academy demo users and optional sample offers."""
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.offers_app.services import create_offer
from apps.users_app.models import UserProfile

DEMO_USERS = (
    ("andrey", "asdasd", UserProfile.Type.CUSTOMER, "Andrey"),
    ("kevin", "asdasd24", UserProfile.Type.BUSINESS, "Kevin"),
)


def check_demo_user(user, password, role):
    """Refuse to replace a conflicting pre-existing account."""
    if not user.check_password(password) or not UserProfile.objects.filter(
        user=user, type=role,
    ).exists():
        raise CommandError(
            f"Existing account {user.username} conflicts with demo setup.",
        )


def ensure_demo_user(username, password, role, first_name):
    """Create missing demo accounts without replacing existing account data."""
    user, created = get_user_model().objects.get_or_create(
        username=username,
        defaults={
            "email": f"{username}@example.test", "first_name": first_name,
        },
    )
    if created:
        user.set_password(password)
        user.save(update_fields=["password"])
        UserProfile.objects.create(user=user, type=role)
    check_demo_user(user, password, role)
    return user


def package_data(kind, title, price, days, revisions, features):
    """Build package terms for a sample offer."""
    return {
        "offer_type": kind, "title": title, "price": price,
        "delivery_time_in_days": days, "revisions": revisions,
        "features": features,
    }


def sample_offer_payload():
    """Return one documented three-package demo offer."""
    return {
        "title": "API integration and development",
        "description": "Demo offer for connecting and developing REST APIs.",
        "details": [
            package_data("basic", "API integration", 100, 5, 1, ["One API"]),
            package_data("standard", "REST API", 250, 10, 3,
                         ["API and tests"]),
            package_data("premium", "Full API", 500, 15, -1,
                         ["API, tests and docs"]),
        ],
    }


def ensure_sample_offer(user):
    """Populate an initial listing when the demo provider has none."""
    if not user.offers.exists():
        create_offer(user, sample_offer_payload())


class Command(BaseCommand):
    """Provision demo access explicitly in a local development database."""

    help = "Create public Academy demo accounts and one example offer."

    def add_arguments(self, parser):
        """Register the option to skip creating the example offer."""
        parser.add_argument("--accounts-only", action="store_true")

    @transaction.atomic
    def handle(self, *args, **options):
        """Seed demo accounts and optional data in development only."""
        if not settings.DEBUG:
            raise CommandError(
                "Demo accounts are restricted to local development.",
            )
        users = [ensure_demo_user(*data) for data in DEMO_USERS]
        if not options["accounts_only"]:
            ensure_sample_offer(users[1])
        self.stdout.write(
            self.style.SUCCESS("Coderr demo accounts are ready."),
        )
