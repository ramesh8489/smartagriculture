"""Agronomy soil health analyzer and NPK fertilizer dosage calculator."""
from decimal import Decimal


CROP_NPK_TARGETS = {
    "rice": (50, 25, 25),
    "paddy": (50, 25, 25),
    "wheat": (50, 24, 16),
    "maize": (55, 25, 20),
    "tomato": (45, 30, 30),
    "potato": (55, 30, 40),
    "sugarcane": (110, 40, 45),
    "cotton": (40, 20, 20),
    "groundnut": (12, 20, 18),
}


def _level_status(value, low_thresh, high_thresh):
    if value < low_thresh:
        return "Low", "danger", 0.35
    if value <= high_thresh:
        return "Medium", "warning", 0.65
    return "High", "success", 0.95


def evaluate_soil_report(report):
    """Returns pH evaluation, NPK ratings, and fertilizer prescription per acre + whole farm."""
    ph = float(report.ph_level)
    n_val = float(report.nitrogen_kg_ha)
    p_val = float(report.phosphorus_kg_ha)
    k_val = float(report.potassium_kg_ha)
    oc_val = float(report.organic_carbon_pct)
    acres = float(report.farm.area_in_acres) if report.farm_id else 1.0

    if ph < 5.5:
        ph_status = ("Strongly Acidic", "danger", "Apply 200-250 kg/acre agricultural lime before sowing.")
    elif ph < 6.0:
        ph_status = ("Slightly Acidic", "warning", "Apply 100 kg/acre agricultural lime or dolomite.")
    elif ph <= 7.5:
        ph_status = ("Optimal (Neutral)", "success", "Soil pH is ideal for nutrient absorption.")
    elif ph <= 8.3:
        ph_status = ("Slightly Alkaline", "warning", "Incorporate gypsum (100 kg/acre) + green manure.")
    else:
        ph_status = ("Strongly Alkaline", "danger", "Apply gypsum (200 kg/acre) and leach excess salts.")

    n_rating = _level_status(n_val, 280.0, 560.0)
    p_rating = _level_status(p_val, 10.0, 25.0)
    k_rating = _level_status(k_val, 108.0, 280.0)
    oc_rating = _level_status(oc_val, 0.5, 0.75)

    crop_key = report.target_crop.name.lower() if report.target_crop else ""
    base_n, base_p, base_k = (45, 25, 25)
    for k_name, npk_tuple in CROP_NPK_TARGETS.items():
        if k_name in crop_key:
            base_n, base_p, base_k = npk_tuple
            break

    # Adjust target dosage by soil fertility rating (kg nutrient/acre)
    factor_map = {"Low": 1.2, "Medium": 1.0, "High": 0.7}
    req_n = round(base_n * factor_map[n_rating[0]], 1)
    req_p = round(base_p * factor_map[p_rating[0]], 1)
    req_k = round(base_k * factor_map[k_rating[0]], 1)

    # Convert nutrient kg/acre -> commercial fertilizers (DAP 18-46-0, Urea 46-0-0, MOP 0-0-60)
    dap_kg_acre = round(req_p / 0.46, 1)
    n_from_dap = dap_kg_acre * 0.18
    remaining_n = max(0.0, req_n - n_from_dap)
    urea_kg_acre = round(remaining_n / 0.46, 1)
    mop_kg_acre = round(req_k / 0.60, 1)
    compost_kg_acre = 1000.0 if oc_rating[0] == "Low" else 500.0

    health_score = round(
        (
            (30 if ph_status[1] == "success" else (20 if ph_status[1] == "warning" else 10))
            + (n_rating[2] * 25)
            + (p_rating[2] * 20)
            + (k_rating[2] * 15)
            + (oc_rating[2] * 10)
        )
    )

    return {
        "health_score": min(100, health_score),
        "ph_status": ph_status,
        "n_rating": n_rating,
        "p_rating": p_rating,
        "k_rating": k_rating,
        "oc_rating": oc_rating,
        "dosage_per_acre": {
            "urea_kg": urea_kg_acre,
            "dap_kg": dap_kg_acre,
            "mop_kg": mop_kg_acre,
            "compost_kg": compost_kg_acre,
        },
        "dosage_total_farm": {
            "acres": round(acres, 2),
            "urea_kg": round(urea_kg_acre * acres, 1),
            "dap_kg": round(dap_kg_acre * acres, 1),
            "mop_kg": round(mop_kg_acre * acres, 1),
            "compost_kg": round(compost_kg_acre * acres, 1),
        },
    }
