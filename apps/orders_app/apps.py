"""Django application configuration."""
from django.apps import AppConfig


class OrdersAppConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.orders_app"
    label = "orders_app"
