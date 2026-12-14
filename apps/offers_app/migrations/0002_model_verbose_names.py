"""Add explicit display labels without altering database fields."""
from django.db import migrations


class Migration(migrations.Migration):
    """Record the model display metadata requested in the code review."""

    dependencies = [("offers_app", "0001_initial")]

    operations = [
        migrations.AlterModelOptions(
            name="offer",
            options={
                "ordering": ["-updated_at", "-pk"],
                "verbose_name": "offer",
                "verbose_name_plural": "offers",
            },
        ),
        migrations.AlterModelOptions(
            name="offerdetail",
            options={
                "ordering": ["pk"],
                "verbose_name": "offer detail",
                "verbose_name_plural": "offer details",
            },
        ),
    ]
