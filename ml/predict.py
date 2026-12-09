"""Crop recommendation predictions from the trained model."""

import os

import joblib
import pandas as pd


FEATURES = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]
MODEL_PATH = os.path.join(os.path.dirname(__file__), "crop_model.pkl")
_model = None


def recommend(values, limit=3):
    global _model
    if _model is None:
        _model = joblib.load(MODEL_PATH)

    sample = pd.DataFrame(
        [[float(values[name]) for name in FEATURES]],
        columns=FEATURES,
    )
    probabilities = _model.predict_proba(sample)[0]
    ranked = sorted(
        zip(_model.classes_, probabilities),
        key=lambda item: item[1],
        reverse=True,
    )

    return [
        {"crop": crop, "probability": round(float(probability), 4)}
        for crop, probability in ranked[:limit]
    ]
