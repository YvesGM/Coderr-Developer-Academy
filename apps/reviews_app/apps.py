"""Django application configuration."""
from django.apps import AppConfig


class ReviewsAppConfig(AppConfig):
    """Configure the reviews application and preserve its label."""
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.reviews_app"
    label = "reviews_app"
