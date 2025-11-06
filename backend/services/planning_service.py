from __future__ import annotations

from typing import Dict, Any


def estimate_profitability(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Mock profitability estimator using simple assumptions.

    Inputs (expected): crop_type, area_acres, rainfall, fertilizer_used, temperature
    Returns: predicted_yield (tons/acre), price_per_ton, cost_per_acre, profit_per_acre
    """
    crop_type = str(payload.get("crop_type", "Generic"))
    area_acres = float(payload.get("area_acres", 1))
    rainfall = float(payload.get("rainfall", 500))
    fertilizer = float(payload.get("fertilizer_used", payload.get("fertilizer", 120)))
    temperature = float(payload.get("temperature", 25))

    # Naive mock yield model (tons/acre)
    base_yield = 2.0
    if rainfall < 300:
        base_yield -= 0.4
    elif rainfall > 900:
        base_yield -= 0.2
    if 18 <= temperature <= 32:
        base_yield += 0.3
    if fertilizer < 50:
        base_yield -= 0.2
    elif fertilizer > 250:
        base_yield -= 0.1

    predicted_yield_per_acre = max(0.5, round(base_yield, 2))

    # Mock price per ton by crop
    crop_price = {
        "Rice": 220.0, "Wheat": 200.0, "Maize": 180.0, "Cotton": 260.0, "Sugarcane": 80.0,
    }
    price_per_ton = crop_price.get(crop_type, 190.0)

    # Mock costs (fertilizer + base ops)
    cost_per_acre = 150.0 + (fertilizer * 0.3)

    revenue_per_acre = predicted_yield_per_acre * price_per_ton
    profit_per_acre = round(revenue_per_acre - cost_per_acre, 2)

    return {
        "crop_type": crop_type,
        "area_acres": area_acres,
        "predicted_yield_per_acre": predicted_yield_per_acre,
        "price_per_ton": price_per_ton,
        "cost_per_acre": round(cost_per_acre, 2),
        "profit_per_acre": profit_per_acre,
        "revenue_per_acre": round(revenue_per_acre, 2),
        "total_profit": round(profit_per_acre * area_acres, 2),
    }


def generate_fertilizer_plan(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Mock NPK plan generator based on simple thresholds.

    Inputs (expected): soil_type, crop_type, N, P, K (optional normalized 0..1)
    Returns: recommendations with N, P, K target ranges and actions.
    """
    soil_type = str(payload.get("soil_type", "Loamy"))
    crop_type = str(payload.get("crop_type", "Generic"))
    n = float(payload.get("N", 0.25))
    p = float(payload.get("P", 0.20))
    k = float(payload.get("K", 0.35))

    recs = []
    plan = {"N": 0, "P": 0, "K": 0}

    def dose(val: float, low: float, high: float) -> int:
        if val < low:
            return 50
        if val < high:
            return 25
        return 0

    plan["N"] = dose(n, 0.2, 0.3)
    plan["P"] = dose(p, 0.2, 0.3)
    plan["K"] = dose(k, 0.3, 0.4)

    if plan["N"]:
        recs.append("Apply nitrogen via urea or compost; split applications recommended.")
    if plan["P"]:
        recs.append("Add rock phosphate or DAP; incorporate into soil before sowing.")
    if plan["K"]:
        recs.append("Use muriate of potash; supplement with crop residues.")
    if soil_type == "Sandy":
        recs.append("Increase organic matter to improve nutrient retention in sandy soils.")

    return {
        "crop_type": crop_type,
        "soil_type": soil_type,
        "npk_kg_per_acre": plan,
        "actions": recs or ["Nutrient balance looks good. Maintain rotation and residue mulch."],
    }


