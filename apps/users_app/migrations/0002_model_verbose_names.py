"""Add explicit display labels without altering database fields."""
from django.db import migrations


class Migration(migrations.Migration):
    """Record the model display metadata requested in the code review."""

    dependencies = [("users_app", "0001_initial")]

    operations = [
        migrations.AlterModelOptions(
            name="userprofile",
            options={
                "ordering": ["user_id"],
                "verbose_name": "user profile",
                "verbose_name_plural": "user profiles",
            },
        ),
    ]
