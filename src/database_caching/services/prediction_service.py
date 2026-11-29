
import hashlib
import json
import uuid

import numpy as np

from sqlalchemy.orm import Session

from database_caching.cache import get_cache, set_cache
from database_caching.crud import create_prediction
from database_caching.services.model_loader import get_model


def generate_cache_key(features: list[float]) -> str:
    
    """Generate a deterministic cache key from input features."""

    normalized_features = [
        round(float(value), 8)
        for value in features]

    payload = json.dumps(
        normalized_features,
        separators=(",", ":"))

    digest = hashlib.sha256(payload.encode()).hexdigest()

    return f"prediction:{digest}"


def predict(
    db: Session,
    features: list[float]) -> dict:
    
    """Generate a prediction, use Redis cache, and persist history."""

    if len(features) != 30:
        raise ValueError("Exactly 30 features are required.")

    if not all(np.isfinite(value) for value in features):
        raise ValueError("Features must contain finite numeric values.")

    cache_key = generate_cache_key(features)

    cached_result = get_cache(cache_key)

    if cached_result is not None:
        result = json.loads(cached_result)
        result["cached"] = True

    else:
        model = get_model()

        input_data = np.array(features, dtype=float).reshape(1, -1)

        prediction_value = int(model.predict(input_data)[0])
        probabilities = model.predict_proba(input_data)[0]

        class_names = {
            0: "Malignant",
            1: "Benign"
        }

        result = {
            "prediction": class_names[prediction_value],
            "prediction_value": prediction_value,
            "probability": float(probabilities[prediction_value]),
            "probabilities": {
                "malignant": float(probabilities[0]),
                "benign": float(probabilities[1]),
            },
            "cached": False
        }

        set_cache(
            cache_key,
            json.dumps(result))

    request_id = str(uuid.uuid4())

    db_record = create_prediction(
        db=db,
        request_id=request_id,
        prediction=result["prediction"],
        probability=result["probability"])

    result["request_id"] = request_id
    result["history_id"] = db_record.id

    return result