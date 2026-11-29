import pytest
from pydantic import ValidationError

from database_caching.api.schemas import PredictionRequest


def test_prediction_request_valid():
    request = PredictionRequest(
        features=[1.0] * 30)

    assert len(request.features) == 30


def test_prediction_request_rejects_too_few_features():
    with pytest.raises(ValidationError):
        PredictionRequest(features=[1.0] * 29)


def test_prediction_request_rejects_too_many_features():
    with pytest.raises(ValidationError):
        PredictionRequest(features=[1.0] * 31)