"""Add explicit display labels without altering database fields."""
from django.db import migrations


class Migration(migrations.Migration):
    """Record the model display metadata requested in the code review."""

    dependencies = [("reviews_app", "0001_initial")]

    operations = [
        migrations.AlterModelOptions(
            name="review",
            options={
                "ordering": ["-updated_at", "-pk"],
                "verbose_name": "review",
                "verbose_name_plural": "reviews",
            },
        ),
    ]
