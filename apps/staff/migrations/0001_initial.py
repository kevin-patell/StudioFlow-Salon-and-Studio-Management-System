import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ("services", "0001_initial"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="StaffMember",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("name", models.CharField(max_length=120)),
                ("slug", models.SlugField(blank=True, max_length=140, unique=True)),
                ("role", models.CharField(max_length=100)),
                ("experience_years", models.PositiveIntegerField(default=1)),
                (
                    "experience_summary",
                    models.CharField(
                        blank=True,
                        help_text="Short highlight, e.g. '8+ years in editorial cutting and balayage.'",
                        max_length=220,
                    ),
                ),
                (
                    "specializations",
                    models.CharField(
                        help_text="Comma-separated specializations (e.g. Balayage, Precision Cuts, Styling).",
                        max_length=255,
                    ),
                ),
                ("bio", models.TextField()),
                ("photo", models.ImageField(blank=True, null=True, upload_to="staff/")),
                ("email", models.EmailField(blank=True, max_length=254)),
                ("phone", models.CharField(blank=True, max_length=30)),
                ("is_featured", models.BooleanField(default=False)),
                ("is_active", models.BooleanField(default=True)),
                ("display_order", models.PositiveIntegerField(default=0)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                (
                    "services",
                    models.ManyToManyField(
                        blank=True,
                        related_name="staff_members",
                        to="services.service",
                    ),
                ),
                (
                    "user",
                    models.OneToOneField(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="staff_profile",
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
            ],
            options={
                "verbose_name": "Staff member",
                "verbose_name_plural": "Staff members",
                "ordering": ["display_order", "name"],
            },
        ),
    ]
