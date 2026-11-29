from datetime import datetime, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import SQLAlchemyError

from database_caching.api import routes
from database_caching.database import get_db
from main import app


@pytest.fixture
def client():
    def override_get_db():
        yield object()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


def test_health_check_healthy(client, monkeypatch):
    monkeypatch.setattr(routes, "get_model", lambda: object())
    monkeypatch.setattr(
        routes, "check_database_connection", lambda: True)
    
    monkeypatch.setattr(
        routes, "check_redis_connection", lambda: True)

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
    assert response.json()["model_loaded"] is True


def test_health_check_degraded(client, monkeypatch):
    monkeypatch.setattr(routes, "get_model", lambda: object())
    monkeypatch.setattr(
        routes, "check_database_connection", lambda: True)
    
    monkeypatch.setattr(
        routes, "check_redis_connection", lambda: False)

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "degraded"


def test_predict_success(client, monkeypatch):
    expected_result = {
        "request_id": "test-request-id",
        "history_id": 1,
        "prediction": "Malignant",
        "prediction_value": 0,
        "probability": 0.99,
        "probabilities": {
            "malignant": 0.99,
            "benign": 0.01,
        },
        "cached": False}

    monkeypatch.setattr(
        routes,
        "predict",
        lambda db, features: expected_result)

    response = client.post(
        "/predict",
        json={"features": [1.0] * 30})

    assert response.status_code == 200
    assert response.json()["prediction"] == "Malignant"
    assert response.json()["cached"] is False


def test_predict_invalid_features(client):
    response = client.post(
        "/predict",
        json={"features": [1.0] * 29})

    assert response.status_code == 422


def test_predict_value_error(client, monkeypatch):
    def raise_value_error(db, features):
        raise ValueError("Invalid prediction input.")

    monkeypatch.setattr(
        routes, "predict", raise_value_error)

    response = client.post(
        "/predict",
        json={"features": [1.0] * 30})

    assert response.status_code == 422
    assert response.json()["detail"] == "Invalid prediction input."


def test_predict_database_error(client, monkeypatch):
    def raise_database_error(db, features):
        raise SQLAlchemyError("Database failure.")

    monkeypatch.setattr(
        routes, "predict", raise_database_error)

    response = client.post(
        "/predict",
        json={"features": [1.0] * 30})

    assert response.status_code == 500
    assert response.json()["detail"] == "Database operation failed."


def test_prediction_history(client, monkeypatch):
    expected_history = [
        {
            "id": 1,
            "request_id": "test-request-id",
            "prediction": "Malignant",
            "probability": 0.99,
            "created_at": datetime.now(timezone.utc)}
    ]

    monkeypatch.setattr(
        routes,
        "get_all_predictions",
        lambda db: expected_history)

    response = client.get("/predictions")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["prediction"] == "Malignant"