"""Django application configuration."""
from django.apps import AppConfig


class OffersAppConfig(AppConfig):
    """Configure the offers application and preserve its label."""
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.offers_app"
    label = "offers_app"
