"""
Pluggable AI image-based crop disease detection module.
Re-exports clean prediction service interface to maintain full backward compatibility.
"""

from .services import (
    predict,
    get_prediction_service,
    PredictionResult,
    BaseDiseasePredictor,
    LocalKerasPredictor,
    ExternalVisionAPIPredictor,
    FallbackUnavailablePredictor,
    STANDARD_DISEASE_CLASSES,
)

__all__ = [
    "predict",
    "get_prediction_service",
    "PredictionResult",
    "BaseDiseasePredictor",
    "LocalKerasPredictor",
    "ExternalVisionAPIPredictor",
    "FallbackUnavailablePredictor",
    "STANDARD_DISEASE_CLASSES",
]
