import io
from decimal import Decimal
from PIL import Image
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import TestCase, Client
from django.urls import reverse
import os
from unittest.mock import patch

from .models import Farmer, Farm, AuditLog, log_activity
from .validators import validate_profile_photo


class RoleAndPermissionsSecurityTests(TestCase):
    def setUp(self):
        # 1. Standard Farmer
        self.farmer_a = Farmer.objects.create_user(
            username="kisan_a", password="password123", role="farmer"
        )
        self.farmer_b = Farmer.objects.create_user(
            username="kisan_b", password="password123", role="farmer"
        )

        # 2. Agriculture Officer
        self.officer = Farmer.objects.create_user(
            username="agri_officer", password="password123", role="officer"
        )

        # 3. Administrator
        self.admin = Farmer.objects.create_superuser(
            username="super_admin", password="password123", email="admin@example.com"
        )

        # Farmer A's Farm
        self.farm_a = Farm.objects.create(
            farmer=self.farmer_a,
            name="Green Valley Farm",
            area_in_acres=Decimal("15.50"),
            district="Pune",
            state="Maharashtra",
        )

        self.client_a = Client()
        self.client_a.login(username="kisan_a", password="password123")

        self.client_b = Client()
        self.client_b.login(username="kisan_b", password="password123")

        self.client_officer = Client()
        self.client_officer.login(username="agri_officer", password="password123")

        self.client_admin = Client()
        self.client_admin.login(username="super_admin", password="password123")

    def test_role_properties_correctly_identified(self):
        """Verify role helpers accurately identify admin, officer, and farmer."""
        self.assertTrue(self.farmer_a.is_farmer_user)
        self.assertFalse(self.farmer_a.is_officer_user)
        self.assertFalse(self.farmer_a.is_admin_user)
        self.assertEqual(self.farmer_a.role_label, "Farmer")

        self.assertTrue(self.officer.is_officer_user)
        self.assertFalse(self.officer.is_admin_user)
        self.assertEqual(self.officer.role_label, "Agriculture Officer")

        self.assertTrue(self.admin.is_admin_user)
        self.assertTrue(self.admin.is_officer_user)
        self.assertEqual(self.admin.role_label, "Administrator")

    def test_farmer_b_cannot_edit_or_delete_farmer_a_farm(self):
        """Farmer B gets 404 when trying to update or delete Farmer A's farm."""
        edit_url = reverse("farmers:farm_edit", kwargs={"pk": self.farm_a.pk})
        response = self.client_b.get(edit_url)
        self.assertEqual(response.status_code, 404)

        delete_url = reverse("farmers:farm_delete", kwargs={"pk": self.farm_a.pk})
        response = self.client_b.post(delete_url)
        self.assertEqual(response.status_code, 404)
        self.assertTrue(Farm.objects.filter(pk=self.farm_a.pk).exists())

    def test_farmer_b_cannot_view_farmer_directory(self):
        """Standard farmers cannot access the directory of all farmers."""
        directory_url = reverse("farmers:directory")
        response = self.client_a.get(directory_url)
        # Blocked with 403 Forbidden
        self.assertEqual(response.status_code, 403)

    def test_officer_and_admin_can_view_farmer_directory(self):
        """Agriculture Officers and Administrators have access to directory."""
        directory_url = reverse("farmers:directory")

        resp_officer = self.client_officer.get(directory_url)
        self.assertEqual(resp_officer.status_code, 200)
        self.assertContains(resp_officer, "kisan_a")

        resp_admin = self.client_admin.get(directory_url)
        self.assertEqual(resp_admin.status_code, 200)

    def test_farmer_cannot_view_audit_logs(self):
        """Standard farmers are denied access to security audit logs."""
        audit_url = reverse("farmers:audit_logs")
        response = self.client_a.get(audit_url)
        self.assertEqual(response.status_code, 403)

    def test_officer_and_admin_can_view_audit_logs(self):
        """Officers and Administrators can view activity audit logs."""
        # Log a test action
        log_activity(
            user=self.farmer_a,
            action="CREATE",
            model_name="Farm",
            object_id=self.farm_a.pk,
            object_repr=self.farm_a.name,
            details="Registered new farm",
            ip_address="192.168.1.10",
        )

        audit_url = reverse("farmers:audit_logs")
        resp_officer = self.client_officer.get(audit_url)
        self.assertEqual(resp_officer.status_code, 200)
        self.assertContains(resp_officer, "Green Valley Farm")

        resp_admin = self.client_admin.get(audit_url)
        self.assertEqual(resp_admin.status_code, 200)


class FileUploadAndSecurityIntegrityTests(TestCase):
    def test_valid_image_upload_passes(self):
        """A valid JPEG file passes validation."""
        img = Image.new("RGB", (100, 100), color="green")
        buf = io.BytesIO()
        img.save(buf, format="JPEG")
        buf.seek(0)

        uploaded = SimpleUploadedFile("avatar.jpg", buf.getvalue(), content_type="image/jpeg")
        # Should not raise
        validate_profile_photo(uploaded)

    def test_invalid_extension_rejected(self):
        """Files with disallowed extensions (.exe, .sh, .pdf) are rejected."""
        fake_file = SimpleUploadedFile("script.sh", b"#!/bin/bash\necho test", content_type="text/plain")
        with self.assertRaises(ValidationError):
            validate_profile_photo(fake_file)

    def test_fake_image_file_rejected(self):
        """Non-image files disguised with an image extension are rejected by Pillow verification."""
        fake_image = SimpleUploadedFile("malicious.jpg", b"<script>alert(1)</script>", content_type="image/jpeg")
        with self.assertRaises(ValidationError):
            validate_profile_photo(fake_image)

    def test_oversized_file_rejected(self):
        """Files exceeding 5 MB are rejected."""
        # 6 MB of dummy data
        large_data = b"0" * (6 * 1024 * 1024)
        large_file = SimpleUploadedFile("huge.jpg", large_data, content_type="image/jpeg")
        with self.assertRaises(ValidationError):
            validate_profile_photo(large_file)


class AuditLoggingTests(TestCase):
    def setUp(self):
        self.farmer = Farmer.objects.create_user(username="audit_farmer", password="password123")

    def test_log_activity_creates_record(self):
        initial_count = AuditLog.objects.count()
        entry = log_activity(
            user=self.farmer,
            action="EXPORT",
            model_name="Report",
            object_id="101",
            object_repr="Annual Report",
            details="Farmer downloaded PDF",
            ip_address="127.0.0.1",
        )
        self.assertIsNotNone(entry)
        self.assertEqual(AuditLog.objects.count(), initial_count + 1)
        self.assertEqual(entry.action, "EXPORT")
        self.assertEqual(entry.user, self.farmer)
        self.assertEqual(entry.ip_address, "127.0.0.1")


class EnsureAdminCommandTests(TestCase):
    def test_ensure_admin_creates_and_updates_admin_from_env(self):
        with patch.dict(
            os.environ,
            {
                "DJANGO_SUPERUSER_USERNAME": "EnvAdmin",
                "DJANGO_SUPERUSER_PASSWORD": "StrongPass@123",
                "DJANGO_SUPERUSER_EMAIL": "envadmin@example.com",
            },
            clear=False,
        ):
            call_command("ensure_admin")
            user = Farmer.objects.get(username="EnvAdmin")
            self.assertTrue(user.is_staff)
            self.assertTrue(user.is_superuser)
            self.assertEqual(user.role, "admin")
            self.assertTrue(user.check_password("StrongPass@123"))

            # Idempotent re-run updates password without error
            with patch.dict(os.environ, {"DJANGO_SUPERUSER_PASSWORD": "UpdatedPass@456"}, clear=False):
                call_command("ensure_admin")
                user.refresh_from_db()
                self.assertTrue(user.check_password("UpdatedPass@456"))

    def test_ensure_admin_skips_when_env_missing(self):
        with patch.dict(os.environ, {}, clear=True):
            call_command("ensure_admin")
            self.assertFalse(Farmer.objects.filter(username="EnvAdmin").exists())


class LanguageSwitchTests(TestCase):
    def test_switch_to_tamil_and_back_to_english(self):
        client = Client()
        # Default is English
        login_resp = client.get(reverse("farmers:login"))
        self.assertContains(login_resp, 'data-lang="en"')
        self.assertContains(login_resp, 'name="language" value="ta"')

        # Switch to Tamil via /i18n/setlang/
        resp_ta = client.post(
            reverse("set_language"),
            {"language": "ta", "next": reverse("farmers:login")},
            follow=True,
        )
        self.assertEqual(resp_ta.status_code, 200)
        self.assertContains(resp_ta, 'data-lang="ta"')
        self.assertContains(resp_ta, "i18n.js")

        # Switch back to English
        resp_en = client.post(
            reverse("set_language"),
            {"language": "en", "next": reverse("farmers:login")},
            follow=True,
        )
        self.assertEqual(resp_en.status_code, 200)
        self.assertContains(resp_en, 'data-lang="en"')

    def test_tamil_language_persists_across_modules(self):
        Farmer.objects.create_user(username="lang_user", password="password123", role="farmer")
        client = Client()
        client.login(username="lang_user", password="password123")
        client.post(reverse("set_language"), {"language": "ta", "next": "/"})

        for url_name in (
            "dashboard:home",
            "farmers:farm_list",
            "crops:cycle_list",
            "irrigation:schedule_list",
            "market:price_list",
            "sales:sale_list",
            "inventory:item_list",
            "schemes:list",
            "soil:list",
            "operations:hub",
            "marketplace:list",
            "livestock:hub",
            "alerts:list",
            "reports:home",
        ):
            resp = client.get(reverse(url_name))
            self.assertEqual(resp.status_code, 200, f"Failed for {url_name}")
            self.assertContains(resp, 'data-lang="ta"')
            self.assertContains(resp, "i18n.js")


class AdminUserManagementTests(TestCase):
    def setUp(self):
        self.farmer = Farmer.objects.create_user(
            username="dir_farmer", password="password123", role="farmer"
        )
        self.officer = Farmer.objects.create_user(
            username="dir_officer", password="password123", role="officer"
        )
        self.admin = Farmer.objects.create_superuser(
            username="dir_admin", password="password123", email="dir_admin@example.com", role="admin"
        )

        self.client_farmer = Client()
        self.client_farmer.login(username="dir_farmer", password="password123")

        self.client_officer = Client()
        self.client_officer.login(username="dir_officer", password="password123")

        self.client_admin = Client()
        self.client_admin.login(username="dir_admin", password="password123")

    def test_non_admin_cannot_access_admin_user_actions(self):
        for client_obj in (self.client_farmer, self.client_officer):
            self.assertEqual(
                client_obj.get(reverse("farmers:admin_user_create")).status_code, 403
            )
            self.assertEqual(
                client_obj.post(
                    reverse("farmers:admin_user_role", kwargs={"pk": self.farmer.pk}),
                    {"role": "officer"},
                ).status_code,
                403,
            )
            self.assertEqual(
                client_obj.post(
                    reverse("farmers:admin_user_toggle_active", kwargs={"pk": self.farmer.pk})
                ).status_code,
                403,
            )

    def test_admin_can_create_officer_and_update_role_and_status(self):
        resp_create = self.client_admin.post(
            reverse("farmers:admin_user_create"),
            {
                "username": "new_officer1",
                "first_name": "Arun",
                "last_name": "Kumar",
                "email": "arun@example.com",
                "phone_number": "9876543210",
                "role": "officer",
                "state": "Tamil Nadu",
                "district": "Coimbatore",
                "password1": "StrongPass@789",
                "password2": "StrongPass@789",
            },
            follow=True,
        )
        self.assertEqual(resp_create.status_code, 200)
        created = Farmer.objects.get(username="new_officer1")
        self.assertEqual(created.role, "officer")
        self.assertFalse(created.is_staff)
        self.assertFalse(created.is_farmer)

        # Promote to admin
        resp_role = self.client_admin.post(
            reverse("farmers:admin_user_role", kwargs={"pk": self.farmer.pk}),
            {"role": "admin"},
            follow=True,
        )
        self.assertEqual(resp_role.status_code, 200)
        self.farmer.refresh_from_db()
        self.assertEqual(self.farmer.role, "admin")
        self.assertTrue(self.farmer.is_staff)

        # Deactivate farmer
        resp_toggle = self.client_admin.post(
            reverse("farmers:admin_user_toggle_active", kwargs={"pk": self.farmer.pk}),
            follow=True,
        )
        self.assertEqual(resp_toggle.status_code, 200)
        self.farmer.refresh_from_db()
        self.assertFalse(self.farmer.is_active)
        self.assertTrue(AuditLog.objects.filter(object_repr="dir_farmer", action="SECURITY").exists())

    def test_admin_cannot_demote_or_deactivate_self(self):
        self.client_admin.post(
            reverse("farmers:admin_user_role", kwargs={"pk": self.admin.pk}),
            {"role": "farmer"},
        )
        self.admin.refresh_from_db()
        self.assertEqual(self.admin.role, "admin")

        self.client_admin.post(
            reverse("farmers:admin_user_toggle_active", kwargs={"pk": self.admin.pk})
        )
        self.admin.refresh_from_db()
        self.assertTrue(self.admin.is_active)

    def test_directory_search_and_role_filter(self):
        resp = self.client_admin.get(
            reverse("farmers:directory"),
            {"q": "dir_officer", "role": "officer", "status": "active"},
        )
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "dir_officer")
        self.assertNotContains(resp, "dir_farmer")
