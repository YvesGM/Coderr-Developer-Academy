"""Django application configuration."""
from django.apps import AppConfig


class ReviewsAppConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.reviews_app"
    label = "reviews_app"
