from unittest.mock import MagicMock
import pytest
import database_caching.database as database


def test_get_db_closes_session(monkeypatch):
    mock_session = MagicMock()

    monkeypatch.setattr(
        database,
        "SessionLocal",
        lambda: mock_session)

    db_generator = database.get_db()

    db = next(db_generator)

    assert db is mock_session

    with pytest.raises(StopIteration):
        next(db_generator)

    mock_session.close.assert_called_once()
    
    
def test_get_db_rolls_back_on_exception(monkeypatch):
    mock_session = MagicMock()

    monkeypatch.setattr(
        database,
        "SessionLocal",
        lambda: mock_session)

    db_generator = database.get_db()

    next(db_generator)

    with pytest.raises(RuntimeError):
        db_generator.throw(RuntimeError("Database operation failed"))

    mock_session.rollback.assert_called_once()
    mock_session.close.assert_called_once()