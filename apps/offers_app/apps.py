"""Django application configuration."""
from django.apps import AppConfig


class OffersAppConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.offers_app"
    label = "offers_app"
