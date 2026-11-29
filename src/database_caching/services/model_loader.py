import joblib
from pathlib import Path

from database_caching.config import BASE_DIR


MODEL_PATH = BASE_DIR / "artifacts" / "model.joblib"

_model = None


def load_model():
    global _model

    if _model is None:
        if not MODEL_PATH.exists():
            raise FileNotFoundError(
                f"Model file not found: {MODEL_PATH}"
            )

        _model = joblib.load(MODEL_PATH)

    return _model


def get_model():
    return load_model()