"""
Disease Prediction Service Architecture.

Design:
Provides a pluggable, secure abstraction for crop leaf disease detection.
- `BaseDiseasePredictor`: Abstract base class defining the predictor contract.
- `LocalKerasPredictor`: Pluggable local CNN model (e.g. PlantVillage .h5 or .onnx).
- `ExternalVisionAPIPredictor`: Pluggable approved Vision API (e.g. Google Cloud Vision, Azure Custom Vision).
- `FallbackUnavailablePredictor`: Default safe handler when no model file or API key is configured.

CRITICAL INTEGRITY RULE:
If neither a trained model file nor an approved vision API key is configured,
the service NEVER invents a diagnosis, NEVER returns random fake labels,
and clearly reports that AI prediction is unavailable.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
import os
from pathlib import Path
from typing import Optional, Dict, Any, List
import logging
from django.conf import settings

logger = logging.getLogger(__name__)

# Standard class mapping for future trained model deployment
STANDARD_DISEASE_CLASSES = [
    "Healthy",
    "Tomato - Early Blight",
    "Tomato - Late Blight",
    "Tomato - Leaf Mold",
    "Potato - Early Blight",
    "Potato - Late Blight",
    "Maize - Common Rust",
    "Rice - Bacterial Leaf Blight",
    "Rice - Brown Spot",
    "Wheat - Leaf Rust",
]


@dataclass
class PredictionResult:
    """Standardized result returned by all predictors."""

    is_available: bool
    status: str  # 'done', 'unavailable', 'failed'
    label: Optional[str] = None
    confidence: Optional[float] = None
    is_healthy: bool = False
    severity: str = "unknown"
    message: str = ""
    raw: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "is_available": self.is_available,
            "status": self.status,
            "label": self.label,
            "confidence": self.confidence,
            "is_healthy": self.is_healthy,
            "severity": self.severity,
            "message": self.message,
            "raw": self.raw,
        }


class BaseDiseasePredictor(ABC):
    """Abstract contract for disease inference backends."""

    @abstractmethod
    def is_configured(self) -> bool:
        """Returns True only if weights, model file, or credentials exist."""
        pass

    @abstractmethod
    def predict(self, image_path: str) -> PredictionResult:
        """Run image inference and return a PredictionResult."""
        pass


class LocalKerasPredictor(BaseDiseasePredictor):
    """
    Connects to a locally trained deep learning model (e.g. Keras/TensorFlow .h5).
    Activated only when the model file exists on disk.
    """

    def __init__(self, model_path: Optional[Path] = None, class_names: Optional[List[str]] = None):
        if model_path:
            self.model_path = Path(model_path)
        else:
            configured_path = getattr(settings, "DISEASE_MODEL_PATH", None)
            if configured_path:
                self.model_path = Path(configured_path)
            else:
                self.model_path = Path(__file__).resolve().parent / "ml_models" / "crop_disease_model.h5"
        
        self.class_names = class_names or getattr(settings, "DISEASE_CLASS_NAMES", STANDARD_DISEASE_CLASSES)

    def is_configured(self) -> bool:
        return self.model_path.exists() and self.model_path.is_file()

    def predict(self, image_path: str) -> PredictionResult:
        if not self.is_configured():
            return PredictionResult(
                is_available=False,
                status="unavailable",
                message=f"Local model file not found at '{self.model_path}'.",
                raw={"backend": "local_keras", "configured": False},
            )

        try:
            import numpy as np
            from tensorflow.keras.models import load_model
            from tensorflow.keras.preprocessing import image as keras_image

            model = load_model(self.model_path)
            img = keras_image.load_img(image_path, target_size=(224, 224))
            arr = keras_image.img_to_array(img) / 255.0
            arr = np.expand_dims(arr, axis=0)

            predictions = model.predict(arr)[0]
            idx = int(np.argmax(predictions))
            label = self.class_names[idx] if idx < len(self.class_names) else "Unknown"
            confidence = round(float(predictions[idx]) * 100, 2)
            is_healthy = label.lower() == "healthy"

            severity = "low" if is_healthy else ("high" if "blight" in label.lower() else "moderate")

            return PredictionResult(
                is_available=True,
                status="done",
                label=label,
                confidence=confidence,
                is_healthy=is_healthy,
                severity=severity,
                message=f"Model inference completed with {confidence}% confidence.",
                raw={"backend": "local_keras", "predictions": predictions.tolist(), "class": label},
            )
        except Exception as exc:
            logger.exception("Error executing local model prediction: %s", exc)
            return PredictionResult(
                is_available=False,
                status="failed",
                message=f"Model execution error: {str(exc)}",
                raw={"backend": "local_keras", "error": str(exc)},
            )


class ExternalVisionAPIPredictor(BaseDiseasePredictor):
    """
    Connects to an approved remote Vision API (e.g. Google Cloud Vision, Azure Custom Vision, or Plant.id).
    Activated only when an API key and endpoint are explicitly provided in environment.
    """

    def __init__(self):
        self.api_key = os.environ.get("DISEASE_VISION_API_KEY") or getattr(settings, "DISEASE_VISION_API_KEY", "")
        self.api_url = os.environ.get("DISEASE_VISION_API_URL") or getattr(settings, "DISEASE_VISION_API_URL", "")

    def is_configured(self) -> bool:
        return bool(self.api_key and self.api_url)

    def predict(self, image_path: str) -> PredictionResult:
        if not self.is_configured():
            return PredictionResult(
                is_available=False,
                status="unavailable",
                message="Approved Vision API credentials not configured in environment.",
                raw={"backend": "vision_api", "configured": False},
            )

        try:
            import requests
            with open(image_path, "rb") as img_file:
                files = {"image": img_file}
                headers = {"Authorization": f"Bearer {self.api_key}"}
                response = requests.post(self.api_url, files=files, headers=headers, timeout=10)
                response.raise_for_status()
                data = response.json()

            label = data.get("label", "Unknown")
            confidence = round(float(data.get("confidence", 0.0)), 2)
            is_healthy = bool(data.get("is_healthy", False))
            severity = data.get("severity", "moderate")

            return PredictionResult(
                is_available=True,
                status="done",
                label=label,
                confidence=confidence,
                is_healthy=is_healthy,
                severity=severity,
                message=f"Vision API returned {label} ({confidence}%).",
                raw={"backend": "vision_api", "response": data},
            )
        except Exception as exc:
            logger.warning("Vision API request failed: %s", exc)
            return PredictionResult(
                is_available=False,
                status="failed",
                message=f"Vision API request failed: {str(exc)}",
                raw={"backend": "vision_api", "error": str(exc)},
            )


class FallbackUnavailablePredictor(BaseDiseasePredictor):
    """
    Guarantees transparency when no model or API is configured.
    Never invents diagnoses or claims training.
    """

    def is_configured(self) -> bool:
        return True

    def predict(self, image_path: str) -> PredictionResult:
        return PredictionResult(
            is_available=False,
            status="unavailable",
            label=None,
            confidence=None,
            is_healthy=False,
            severity="unknown",
            message=(
                "AI automated prediction is currently unavailable. No trained deep learning model "
                "(.h5/.onnx) or approved Vision API is configured in the environment. "
                "Your leaf image has been securely stored in your scan history. "
                "Please review the symptom library below or consult an agronomist."
            ),
            raw={
                "backend": "none",
                "is_configured": False,
                "note": "Production requires a trained model at apps/disease/ml_models/ or a Vision API key.",
            },
        )


class DiseasePredictionService:
    """
    Service orchestrator selecting the active predictor.
    Priority:
    1. Local Keras model (if model file exists).
    2. External Vision API (if API credentials exist).
    3. Fallback Unavailable Predictor (cleanly notifies user without fake predictions).
    """

    def __init__(self, predictors: Optional[List[BaseDiseasePredictor]] = None):
        if predictors:
            self.predictors = predictors
        else:
            self.predictors = [
                LocalKerasPredictor(),
                ExternalVisionAPIPredictor(),
            ]
        self.fallback = FallbackUnavailablePredictor()

    def get_active_predictor(self) -> BaseDiseasePredictor:
        for predictor in self.predictors:
            if predictor.is_configured():
                return predictor
        return self.fallback

    def is_ai_available(self) -> bool:
        active = self.get_active_predictor()
        return not isinstance(active, FallbackUnavailablePredictor)

    def predict(self, image_path: str) -> PredictionResult:
        active = self.get_active_predictor()
        return active.predict(image_path)


# Singleton factory helper
_service_instance = None


def get_prediction_service() -> DiseasePredictionService:
    global _service_instance
    if _service_instance is None:
        _service_instance = DiseasePredictionService()
    return _service_instance


def predict(image_path: str) -> Dict[str, Any]:
    """
    Public module helper for backward compatibility with existing views.
    Returns a dictionary representation of PredictionResult.
    """
    service = get_prediction_service()
    result = service.predict(image_path)
    return result.to_dict()
