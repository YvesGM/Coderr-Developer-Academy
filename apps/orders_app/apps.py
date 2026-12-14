"""Django application configuration."""
from django.apps import AppConfig


class OrdersAppConfig(AppConfig):
    """Configure the orders application and preserve its label."""
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.orders_app"
    label = "orders_app"
