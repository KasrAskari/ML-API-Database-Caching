from datetime import datetime

from pydantic import BaseModel, Field


class PredictionRequest(BaseModel):
    features: list[float] = Field(
        ...,
        min_length=30,
        max_length=30,
        description="Exactly 30 numerical features.")


class PredictionResponse(BaseModel):
    request_id: str
    history_id: int
    prediction: str
    prediction_value: int
    probability: float
    probabilities: dict[str, float]
    cached: bool


class PredictionHistoryResponse(BaseModel):
    id: int
    request_id: str
    prediction: str
    probability: float
    created_at: datetime

    model_config = {
        "from_attributes": True
    }


class HealthResponse(BaseModel):
    status: str
    model_loaded: bool
    database_connected: bool
    redis_connected: bool