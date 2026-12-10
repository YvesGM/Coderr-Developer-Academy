"""Django application configuration."""
from django.apps import AppConfig


class UsersAppConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.users_app"
    label = "users_app"
