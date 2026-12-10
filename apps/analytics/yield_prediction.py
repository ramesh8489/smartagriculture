"""
Yield Prediction — estimates the next likely yield for a crop on a farm,
based on that farm's (or that crop's) own historical harvest data.

DEMO / DEFAULT METHOD: uses a simple linear trend (least-squares fit) over
past yield_quantity_kg values for the same crop, falling back to a plain
average when there isn't enough history for a trend line. No external ML
library required.

TO USE A TRAINED MODEL INSTEAD (e.g. regression on soil/weather/area
features): replace the body of `predict_next_yield` with a call to your
own trained scikit-learn regressor — the CropCycle model already has
area_planted_acres, crop, farm and dates to build features from.
"""

from apps.crops.models import CropCycle


def predict_next_yield(farmer, crop):
    """Returns dict {"predicted_kg": float, "method": str, "history_points": int} or None."""
    history = list(
        CropCycle.objects.filter(farmer=farmer, crop=crop)
        .exclude(yield_quantity_kg__isnull=True)
        .order_by("actual_harvest_date")
        .values_list("yield_quantity_kg", flat=True)
    )
    n = len(history)
    if n == 0:
        return None

    values = [float(v) for v in history]

    if n == 1:
        return {"predicted_kg": round(values[0], 2), "method": "single past harvest", "history_points": n}

    if n == 2:
        avg = sum(values) / n
        return {"predicted_kg": round(avg, 2), "method": "average of 2 harvests", "history_points": n}

    # Simple least-squares linear trend over harvest index -> yield
    x = list(range(n))
    x_mean = sum(x) / n
    y_mean = sum(values) / n
    numerator = sum((x[i] - x_mean) * (values[i] - y_mean) for i in range(n))
    denominator = sum((x[i] - x_mean) ** 2 for i in range(n)) or 1
    slope = numerator / denominator
    intercept = y_mean - slope * x_mean
    predicted = intercept + slope * n  # next point after the series

    # Guard against a wild negative-slope extrapolation
    predicted = max(predicted, 0)

    return {"predicted_kg": round(predicted, 2), "method": "linear trend", "history_points": n}


def predict_for_all_crops(farmer):
    """Convenience: predictions for every distinct crop the farmer has grown before."""
    crops = (
        CropCycle.objects.filter(farmer=farmer)
        .exclude(yield_quantity_kg__isnull=True)
        .values_list("crop", flat=True)
        .distinct()
    )
    from apps.crops.models import Crop
    results = []
    for crop_id in crops:
        crop = Crop.objects.get(pk=crop_id)
        prediction = predict_next_yield(farmer, crop)
        if prediction:
            prediction["crop"] = crop
            results.append(prediction)
    return results
