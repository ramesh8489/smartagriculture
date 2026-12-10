import io
import shutil
import tempfile
from datetime import date
from decimal import Decimal
from PIL import Image

from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

from apps.farmers.models import Farmer, Farm
from apps.crops.models import Crop, CropCycle
from .models import Disease, DiseaseScan, DiseaseInfo
from .validators import validate_leaf_image
from .services import (
    PredictionResult,
    BaseDiseasePredictor,
    DiseasePredictionService,
    FallbackUnavailablePredictor,
    LocalKerasPredictor,
    ExternalVisionAPIPredictor,
)


def create_test_image_file(name="test_leaf.jpg", format="JPEG", size=(100, 100), color=(0, 200, 0)):
    """Helper to generate a real, valid in-memory image file for tests."""
    file_obj = io.BytesIO()
    img = Image.new("RGB", size, color=color)
    img.save(file_obj, format=format)
    file_obj.seek(0)
    return SimpleUploadedFile(name, file_obj.read(), content_type=f"image/{format.lower()}")


class DiseaseValidationTests(TestCase):
    """Tests for secure crop leaf image upload, file type, and size validation."""

    def test_valid_jpeg_image_passes_validation(self):
        upload = create_test_image_file("leaf.jpg", "JPEG")
        # Should not raise
        validate_leaf_image(upload)

    def test_valid_png_image_passes_validation(self):
        upload = create_test_image_file("leaf.png", "PNG")
        validate_leaf_image(upload)

    def test_invalid_extension_rejected(self):
        upload = SimpleUploadedFile("leaf.txt", b"plain text content", content_type="text/plain")
        with self.assertRaises(ValidationError) as ctx:
            validate_leaf_image(upload)
        self.assertIn("Unsupported file format", str(ctx.exception))

    def test_fake_image_extension_rejected_by_pillow(self):
        # A text file disguised with a .jpg extension
        upload = SimpleUploadedFile("fake_leaf.jpg", b"MALICIOUS_SCRIPT_CONTENT", content_type="image/jpeg")
        with self.assertRaises(ValidationError) as ctx:
            validate_leaf_image(upload)
        self.assertIn("Corrupt or invalid image", str(ctx.exception))

    def test_file_size_exceeding_5mb_rejected(self):
        # Create an in-memory file larger than 5 MB
        large_content = b"0" * (5 * 1024 * 1024 + 1024)
        upload = SimpleUploadedFile("huge_leaf.jpg", large_content, content_type="image/jpeg")
        with self.assertRaises(ValidationError) as ctx:
            validate_leaf_image(upload)
        self.assertIn("cannot exceed 5 MB", str(ctx.exception))


class PredictionServiceTests(TestCase):
    """Tests for clean prediction service interface, configuration checks, and no-hallucination policy."""

    def test_fallback_when_unconfigured_never_invents_diagnosis(self):
        """When no model file or API is configured, must return unavailable and zero mock labels."""
        fallback = FallbackUnavailablePredictor()
        result = fallback.predict("dummy_path.jpg")

        self.assertFalse(result.is_available)
        self.assertEqual(result.status, "unavailable")
        self.assertIsNone(result.label)
        self.assertIsNone(result.confidence)
        self.assertFalse(result.is_healthy)
        self.assertEqual(result.severity, "unknown")
        self.assertIn("AI automated prediction is currently unavailable", result.message)

    def test_local_keras_reports_unconfigured_when_model_file_missing(self):
        predictor = LocalKerasPredictor(model_path="non_existent_model.h5")
        self.assertFalse(predictor.is_configured())
        result = predictor.predict("dummy_path.jpg")
        self.assertFalse(result.is_available)
        self.assertEqual(result.status, "unavailable")

    def test_vision_api_reports_unconfigured_when_keys_missing(self):
        predictor = ExternalVisionAPIPredictor()
        # By default in test environment, no API key is set
        self.assertFalse(predictor.is_configured())
        result = predictor.predict("dummy_path.jpg")
        self.assertFalse(result.is_available)
        self.assertEqual(result.status, "unavailable")

    def test_service_orchestrator_delegates_to_pluggable_mock_predictor(self):
        """Simulate connecting a verified vision model."""
        class MockTrainedModelPredictor(BaseDiseasePredictor):
            def is_configured(self):
                return True

            def predict(self, image_path):
                return PredictionResult(
                    is_available=True,
                    status="done",
                    label="Tomato - Early Blight",
                    confidence=94.50,
                    is_healthy=False,
                    severity="moderate",
                    message="Mock detection passed",
                )

        service = DiseasePredictionService(predictors=[MockTrainedModelPredictor()])
        self.assertTrue(service.is_ai_available())
        result = service.predict("path.jpg")
        self.assertTrue(result.is_available)
        self.assertEqual(result.label, "Tomato - Early Blight")
        self.assertEqual(result.confidence, 94.50)


class DiseaseScanViewsAndSecurityTests(TestCase):
    """Tests for scan creation, multi-tenant isolation, disease library, and data protection."""

    def setUp(self):
        self.temp_media = tempfile.mkdtemp()
        self.override_media = override_settings(MEDIA_ROOT=self.temp_media)
        self.override_media.enable()

        # Create two distinct farmers
        self.farmer1 = Farmer.objects.create_user(
            username="farmer1", password="password123", phone_number="9876543210"
        )
        self.farmer2 = Farmer.objects.create_user(
            username="farmer2", password="password123", phone_number="9876543211"
        )

        self.farm1 = Farm.objects.create(
            farmer=self.farmer1, name="Green Acres", district="Coimbatore", area_in_acres=Decimal("10.0")
        )
        self.crop_tomato = Crop.objects.create(
            name="Tomato", category="vegetable", average_duration_days=90, water_requirement_mm=400
        )
        self.cycle1 = CropCycle.objects.create(
            farmer=self.farmer1,
            farm=self.farm1,
            crop=self.crop_tomato,
            area_planted_acres=Decimal("2.5"),
            planned_sowing_date=date(2026, 9, 1),
            status="growing",
        )

        self.disease_early_blight = Disease.objects.create(
            name="Tomato - Early Blight",
            scientific_name="Alternaria solani",
            crop=self.crop_tomato,
            severity="moderate",
            symptoms="Dark concentric rings on older leaves.",
            treatment="Spray copper-based fungicide; remove infected leaves.",
            organic_treatment="Neem oil spray (5ml/L).",
            chemical_treatment="Mancozeb 75% WP @ 2.5g/L.",
            prevention="Crop rotation and drip irrigation.",
        )

    def tearDown(self):
        self.override_media.disable()
        shutil.rmtree(self.temp_media, ignore_errors=True)

    def test_disease_info_alias_works(self):
        self.assertEqual(DiseaseInfo.objects.count(), 1)
        self.assertEqual(DiseaseInfo.objects.first().name, "Tomato - Early Blight")

    def test_scan_create_requires_login(self):
        response = self.client.get(reverse("disease:scan_new"))
        self.assertEqual(response.status_code, 302)

    def test_farmer_creates_scan_with_unconfigured_ai_records_safe_status(self):
        self.client.login(username="farmer1", password="password123")
        image = create_test_image_file("tomato_leaf.jpg")

        response = self.client.post(
            reverse("disease:scan_new"),
            {
                "crop_cycle": self.cycle1.pk,
                "image": image,
                "symptoms_observed": "Yellow spots with concentric circles.",
                "notes": "East field plot B.",
            },
        )
        self.assertEqual(response.status_code, 302)

        scan = DiseaseScan.objects.filter(farmer=self.farmer1).first()
        self.assertIsNotNone(scan)
        # Transparent fallback check: No AI is configured, so status must be unavailable
        self.assertEqual(scan.status, "unavailable")
        self.assertFalse(scan.ai_available)
        self.assertFalse(scan.is_healthy)
        self.assertIsNone(scan.predicted_disease)
        self.assertEqual(scan.symptoms_observed, "Yellow spots with concentric circles.")
        # Path must be isolated to farmer
        self.assertIn(f"farmer_{self.farmer1.pk}", scan.image.name)

    def test_multi_tenant_isolation_farmer2_cannot_view_farmer1_scan(self):
        # Create scan for farmer 1
        image = create_test_image_file("sample.jpg")
        scan1 = DiseaseScan.objects.create(
            farmer=self.farmer1,
            crop_cycle=self.cycle1,
            image=image,
            status="unavailable",
            severity="moderate",
        )

        # Log in as Farmer 2
        self.client.login(username="farmer2", password="password123")
        detail_url = reverse("disease:scan_result", kwargs={"pk": scan1.pk})
        response = self.client.get(detail_url)
        # Must return 404 Not Found to prevent data exposure
        self.assertEqual(response.status_code, 404)

    def test_multi_tenant_isolation_farmer2_cannot_delete_farmer1_scan(self):
        image = create_test_image_file("sample2.jpg")
        scan1 = DiseaseScan.objects.create(
            farmer=self.farmer1,
            crop_cycle=self.cycle1,
            image=image,
            status="unavailable",
        )

        self.client.login(username="farmer2", password="password123")
        delete_url = reverse("disease:scan_delete", kwargs={"pk": scan1.pk})
        response = self.client.post(delete_url)
        self.assertEqual(response.status_code, 404)
        # Verify scan was NOT deleted
        self.assertTrue(DiseaseScan.objects.filter(pk=scan1.pk).exists())

    def test_farmer_can_delete_own_scan(self):
        self.client.login(username="farmer1", password="password123")
        image = create_test_image_file("delete_me.jpg")
        scan = DiseaseScan.objects.create(
            farmer=self.farmer1,
            crop_cycle=self.cycle1,
            image=image,
            status="unavailable",
        )

        delete_url = reverse("disease:scan_delete", kwargs={"pk": scan.pk})
        response = self.client.post(delete_url)
        self.assertEqual(response.status_code, 302)
        self.assertFalse(DiseaseScan.objects.filter(pk=scan.pk).exists())

    def test_scan_history_only_displays_own_scans(self):
        image1 = create_test_image_file("f1.jpg")
        image2 = create_test_image_file("f2.jpg")
        DiseaseScan.objects.create(farmer=self.farmer1, image=image1, status="unavailable")
        DiseaseScan.objects.create(farmer=self.farmer2, image=image2, status="unavailable")

        self.client.login(username="farmer1", password="password123")
        response = self.client.get(reverse("disease:scan_history"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["scans"]), 1)
        self.assertEqual(response.context["scans"][0].farmer, self.farmer1)

    def test_disease_library_search_and_filter(self):
        # Search by keyword
        response = self.client.get(reverse("disease:library"), {"q": "concentric"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Tomato - Early Blight")

        # Search by non-matching keyword
        response = self.client.get(reverse("disease:library"), {"q": "nonexistent_pest"})
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "Tomato - Early Blight")

        # Filter by crop
        response = self.client.get(reverse("disease:library"), {"crop": self.crop_tomato.pk})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Tomato - Early Blight")

    def test_disease_detail_view_displays_treatment_guidance(self):
        url = reverse("disease:disease_detail", kwargs={"pk": self.disease_early_blight.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Alternaria solani")
        self.assertContains(response, "Neem oil spray")
        self.assertContains(response, "Mancozeb 75% WP")
        self.assertContains(response, "Crop rotation and drip irrigation")
