import json
from unittest.mock import MagicMock

import pytest

import database_caching.services.prediction_service as service


@pytest.fixture
def mock_model():
    model = MagicMock()
    model.predict.return_value = [0]
    model.predict_proba.return_value = [[0.9, 0.1]]
    return model


@pytest.fixture
def mock_db():
    db = MagicMock()
    record = MagicMock()
    record.id = 1
    db_record = record
    return db, db_record


def test_generate_cache_key_is_deterministic():
    features = [1.0] * 30

    first_key = service.generate_cache_key(features)
    second_key = service.generate_cache_key(features)

    assert first_key == second_key


def test_generate_cache_key_changes_with_input():
    first_features = [1.0] * 30
    second_features = [2.0] + [1.0] * 29

    assert (
        service.generate_cache_key(first_features)
        != service.generate_cache_key(second_features))


def test_predict_cache_miss(monkeypatch, mock_model, mock_db):
    db, record = mock_db
    features = [1.0] * 30

    monkeypatch.setattr(service, "get_cache", lambda key: None)
    monkeypatch.setattr(service, "get_model", lambda: mock_model)
    monkeypatch.setattr(service, "set_cache", lambda key, value: True)
    monkeypatch.setattr(
        service,
        "create_prediction",
        lambda **kwargs: record)

    result = service.predict(db, features)

    assert result["prediction"] == "Malignant"
    assert result["prediction_value"] == 0
    assert result["probability"] == pytest.approx(0.9)
    assert result["cached"] is False
    assert result["history_id"] == 1

    mock_model.predict.assert_called_once()
    mock_model.predict_proba.assert_called_once()


def test_predict_cache_hit(monkeypatch, mock_model, mock_db):
    db, record = mock_db
    features = [1.0] * 30

    cached_data = {
        "prediction": "Benign",
        "prediction_value": 1,
        "probability": 0.95,
        "probabilities": {
            "malignant": 0.05,
            "benign": 0.95,
        },
        "cached": False
    }

    monkeypatch.setattr(
        service,
        "get_cache",
        lambda key: json.dumps(cached_data))
    
    monkeypatch.setattr(service, "get_model", lambda: mock_model)
    monkeypatch.setattr(
        service,
        "create_prediction",
        lambda **kwargs: record)

    result = service.predict(db, features)

    assert result["prediction"] == "Benign"
    assert result["cached"] is True
    assert result["history_id"] == 1

    mock_model.predict.assert_not_called()


def test_predict_rejects_invalid_feature_count(mock_db):
    db, _ = mock_db

    with pytest.raises(ValueError, match="30 features"):
        service.predict(db, [1.0] * 29)


def test_predict_rejects_non_finite_features(mock_db):
    db, _ = mock_db

    features = [1.0] * 30
    features[0] = float("nan")

    with pytest.raises(ValueError, match="finite"):
        service.predict(db, features)