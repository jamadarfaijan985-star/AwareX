from pathlib import Path
import joblib


BASE_DIR = Path(__file__).resolve().parents[1]

MODEL_PATH = (
    BASE_DIR
    / "models"
    / "msme_readiness_model.joblib"
)

_model_data = joblib.load(MODEL_PATH)

model = _model_data["model"]


def predict_msme_readiness(data: dict):

    result = model.predict([data])[0]

    probabilities = model.predict_proba([data])[0]

    confidence = float(max(probabilities))

    return {
        "readiness": result,
        "confidence": round(confidence, 4)
    }