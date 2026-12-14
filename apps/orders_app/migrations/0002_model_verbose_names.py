"""Add explicit display labels without altering database fields."""
from django.db import migrations


class Migration(migrations.Migration):
    """Record the model display metadata requested in the code review."""

    dependencies = [("orders_app", "0001_initial")]

    operations = [
        migrations.AlterModelOptions(
            name="order",
            options={
                "ordering": ["-created_at", "-pk"],
                "verbose_name": "order",
                "verbose_name_plural": "orders",
            },
        ),
    ]
