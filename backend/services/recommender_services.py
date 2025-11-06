def _normalize_inputs(data: dict) -> dict:
    """Normalize incoming payload keys to a consistent schema.

    Expected fields:
      - crop_type, soil_type, rainfall, fertilizer, temperature, pesticide, irrigation

    Accepts synonyms from the frontend as well (e.g., fertilizer_used, pesticide_usage, irrigation_frequency).
    """
    return {
        "crop_type": data.get("crop_type"),
        "soil_type": data.get("soil_type"),
        "rainfall": data.get("rainfall", data.get("Rainfall")),
        "fertilizer": data.get("fertilizer", data.get("fertilizer_used")),
        "temperature": data.get("temperature", data.get("Temperature")),
        "pesticide": data.get("pesticide", data.get("pesticide_usage")),
        "irrigation": data.get("irrigation", data.get("irrigation_frequency")),
    }


def _build_recommendations(inputs: dict) -> list:
    """Return dynamic sustainable recommendations based on normalized inputs."""
    crop_type = inputs.get("crop_type")
    soil_type = inputs.get("soil_type")
    rainfall = inputs.get("rainfall")
    fertilizer = inputs.get("fertilizer")
    temperature = inputs.get("temperature")
    pesticide = inputs.get("pesticide")
    irrigation = inputs.get("irrigation")  # reserved for future rules

    recs = []

    # Rules per requirements
    try:
        # Rainfall-based
        if isinstance(rainfall, (int, float)):
            if rainfall < 400:
                recs.append("Adopt rainwater harvesting and use drip irrigation.")
            if rainfall > 1000:
                recs.append("Use proper drainage systems to prevent waterlogging.")

        # Fertilizer-based
        if isinstance(fertilizer, (int, float)):
            if fertilizer > 150:
                recs.append("Reduce fertilizer usage and use green manure or compost.")
            if fertilizer < 50:
                recs.append("Increase nutrient balance using biofertilizers.")

        # Soil Type-based
        if isinstance(soil_type, str):
            if soil_type == "Sandy":
                recs.append("Add organic matter to improve water and nutrient retention.")
            if soil_type == "Clay":
                recs.append("Use raised beds to improve aeration and drainage.")
            if soil_type == "Loamy":
                recs.append("Maintain crop rotation to preserve fertility.")

        # Temperature-based
        if isinstance(temperature, (int, float)):
            if temperature > 35:
                recs.append("Adopt heat-tolerant crop varieties and mulch to retain soil moisture.")
            if temperature < 15:
                recs.append("Use greenhouse or low tunnel farming for temperature control.")

        # Crop Type-based
        if isinstance(crop_type, str):
            if crop_type == "Rice":
                recs.append("Use alternate wetting and drying (AWD) irrigation to save water.")
            if crop_type == "Wheat":
                recs.append("Apply irrigation during critical growth stages and avoid overwatering.")
            if crop_type == "Maize":
                recs.append("Use drought-tolerant hybrids for low rainfall conditions.")
            if crop_type == "Cotton":
                recs.append("Adopt integrated pest management to reduce pesticide dependency.")
            if crop_type == "Sugarcane":
                recs.append("Use trash mulching to conserve moisture and suppress weeds.")

        # Pesticide Usage-based
        if isinstance(pesticide, (int, float)):
            if pesticide > 5:
                recs.append("Switch to bio-pesticides or neem-based alternatives.")
            if pesticide <= 2:
                recs.append("Monitor pest levels regularly for early detection.")

        # Irrigation-based
        if isinstance(irrigation, (int, float)):
            if irrigation < 3:
                recs.append("Increase irrigation frequency during dry months.")
            if irrigation > 10:
                recs.append("Optimize water use with soil moisture sensors.")
    except Exception:
        # If any unexpected shape, continue with what we have
        pass

    # Reasonable defaults if no rule matched
    if not recs:
        recs.extend([
            "Rotate crops to improve soil health.",
            "Mulch to conserve soil moisture and suppress weeds.",
        ])

    # Deduplicate while preserving order
    seen = set()
    unique = []
    for r in recs:
        if r not in seen:
            seen.add(r)
            unique.append(r)
    return unique


def get_recommendations(data):
    inputs = _normalize_inputs(data or {})
    recommendations = _build_recommendations(inputs)
    return {"recommendations": recommendations}
