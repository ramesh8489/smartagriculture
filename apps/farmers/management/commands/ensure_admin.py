import os
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = (
        "Idempotently creates or updates an admin Farmer account from "
        "DJANGO_SUPERUSER_USERNAME, DJANGO_SUPERUSER_PASSWORD, and optional "
        "DJANGO_SUPERUSER_EMAIL environment variables."
    )

    def handle(self, *args, **options):
        username = os.environ.get("DJANGO_SUPERUSER_USERNAME", "").strip()
        password = os.environ.get("DJANGO_SUPERUSER_PASSWORD", "")
        email = os.environ.get("DJANGO_SUPERUSER_EMAIL", "admin@farmmgmt.local").strip()

        if not username or not password:
            self.stdout.write(
                self.style.WARNING(
                    "Skipping ensure_admin: DJANGO_SUPERUSER_USERNAME or "
                    "DJANGO_SUPERUSER_PASSWORD not set."
                )
            )
            return

        Farmer = get_user_model()
        user, created = Farmer.objects.get_or_create(
            username=username,
            defaults={
                "email": email,
                "role": "admin",
                "is_staff": True,
                "is_superuser": True,
                "is_active": True,
            },
        )
        user.role = "admin"
        user.is_staff = True
        user.is_superuser = True
        user.is_active = True
        if email and not user.email:
            user.email = email
        user.set_password(password)
        user.save()

        action = "Created" if created else "Updated"
        self.stdout.write(
            self.style.SUCCESS(f"{action} administrator account '{username}'.")
        )
