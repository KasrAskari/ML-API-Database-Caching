from unittest.mock import MagicMock

import pytest

import database_caching.services.model_loader as loader


def test_load_model_success(monkeypatch):
    mock_model = MagicMock()

    monkeypatch.setattr(loader, "_model", None)
    monkeypatch.setattr(loader.joblib, "load", lambda path: mock_model)

    model = loader.load_model()

    assert model is mock_model


def test_load_model_cached(monkeypatch):
    mock_model = MagicMock()

    monkeypatch.setattr(loader, "_model", mock_model)

    model = loader.load_model()

    assert model is mock_model


def test_load_model_file_not_found(monkeypatch):
    monkeypatch.setattr(loader, "_model", None)

    mock_path = MagicMock()
    mock_path.exists.return_value = False

    monkeypatch.setattr(loader, "MODEL_PATH", mock_path)

    with pytest.raises(FileNotFoundError):
        loader.load_model()