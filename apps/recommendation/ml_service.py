"""
Crop Recommendation — given soil/climate parameters, suggest the best-fit crops.

This uses the standard feature set from the well-known "Crop Recommendation
Dataset" (N, P, K, temperature, humidity, pH, rainfall -> crop label), which
is the usual basis for this kind of module in an AI/DS mini project. That
makes it a clean drop-in target for a trained classifier.

DEMO MODE (default): scores crops in the catalog using a simple weighted
distance between the input conditions and each crop's known needs
(ideal_soil, water_requirement_mm) plus season match. No training data
required, so the module works immediately.

TO GO LIVE WITH A TRAINED MODEL:
  1. Get the Crop Recommendation Dataset (Kaggle: "Crop Recommendation
     Dataset", ~2200 rows, columns: N, P, K, temperature, humidity, ph,
     rainfall, label).
  2. Train e.g. a RandomForestClassifier or KNN on it with scikit-learn.
  3. `import joblib; joblib.dump(model, "crop_model.pkl")`
  4. Place the file at apps/recommendation/ml_models/crop_model.pkl
  5. pip install scikit-learn joblib
  6. Set USE_DEMO_MODE = False below.
"""

from pathlib import Path
from apps.crops.models import Crop

USE_DEMO_MODE = True
MODEL_PATH = Path(__file__).resolve().parent / "ml_models" / "crop_model.pkl"

SOIL_COMPATIBILITY = {
    # soil_type (from Farm.SOIL_CHOICES) -> crop keywords considered a good fit
    "alluvial": ["rice", "wheat", "sugarcane", "maize", "cotton"],
    "black": ["cotton", "sugarcane", "wheat", "groundnut"],
    "red": ["groundnut", "cotton", "maize", "potato"],
    "laterite": ["cotton", "cashew", "coffee", "tea"],
    "sandy": ["groundnut", "potato", "watermelon"],
    "clay": ["rice", "sugarcane"],
    "loamy": ["tomato", "potato", "maize", "wheat", "rice", "vegetable"],
}


def recommend_crops(soil_type, season=None, rainfall_mm=None, top_n=3):
    """
    Returns a list of dicts: [{"crop": Crop, "score": float 0-100, "reason": str}, ...]
    sorted by score descending.
    """
    if USE_DEMO_MODE or not MODEL_PATH.exists():
        return _recommend_demo(soil_type, season, rainfall_mm, top_n)
    return _recommend_with_model(soil_type, season, rainfall_mm, top_n)


def _recommend_demo(soil_type, season, rainfall_mm, top_n):
    results = []
    good_keywords = SOIL_COMPATIBILITY.get(soil_type, [])

    for crop in Crop.objects.all():
        score = 40  # baseline so every crop gets *some* score
        reasons = []

        name_lower = crop.name.lower()
        if any(k in name_lower for k in good_keywords):
            score += 30
            reasons.append(f"grows well in {soil_type} soil")

        if crop.ideal_soil and soil_type in crop.ideal_soil.lower():
            score += 15
            reasons.append("matches catalog's ideal soil")

        if season and crop.season and season.lower() in crop.season.lower():
            score += 10
            reasons.append(f"fits {season} season")

        if rainfall_mm and crop.water_requirement_mm:
            diff_ratio = abs(rainfall_mm - crop.water_requirement_mm) / max(crop.water_requirement_mm, 1)
            if diff_ratio < 0.2:
                score += 15
                reasons.append("rainfall closely matches water need")
            elif diff_ratio < 0.4:
                score += 5

        score = min(score, 98)
        results.append({
            "crop": crop,
            "score": round(score, 1),
            "reason": "; ".join(reasons) or "general suitability estimate",
        })

    results.sort(key=lambda r: r["score"], reverse=True)
    return results[:top_n]


def _recommend_with_model(soil_type, season, rainfall_mm, top_n):
    """Real inference path — requires scikit-learn + a trained model at MODEL_PATH."""
    import joblib

    model = joblib.load(MODEL_PATH)
    # NOTE: adapt this feature vector to exactly match how you trained the
    # model (N, P, K, temperature, humidity, ph, rainfall is the standard
    # order for the Kaggle Crop Recommendation Dataset).
    features = [[0, 0, 0, 25, 60, 6.5, rainfall_mm or 100]]
    probabilities = model.predict_proba(features)[0]
    classes = model.classes_

    ranked = sorted(zip(classes, probabilities), key=lambda x: x[1], reverse=True)[:top_n]
    results = []
    for label, prob in ranked:
        crop = Crop.objects.filter(name__icontains=label).first()
        results.append({
            "crop": crop,
            "score": round(float(prob) * 100, 1),
            "reason": "model prediction",
        })
    return results
