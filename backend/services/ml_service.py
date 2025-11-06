# services/ml_service.py
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression

def predict_yield(data):
    # Example: dummy ML model for demo
    # Extract input features from data
    rainfall = data.get("rainfall", 0)
    fertilizer = data.get("fertilizer", 0)
    temperature = data.get("temperature", 0)

    # Simple linear relation (placeholder)
    yield_value = 0.5 * rainfall + 0.3 * fertilizer - 0.2 * temperature + 10

    result = {"predicted_yield": round(yield_value, 2)}
    return result
