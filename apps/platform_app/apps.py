"""Django application configuration."""
from django.apps import AppConfig


class PlatformAppConfig(AppConfig):
    """Configure the platform application and preserve its label."""
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.platform_app"
    label = "platform_app"
