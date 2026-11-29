import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from sqlalchemy.exc import IntegrityError

from database_caching.database import Base
from database_caching.crud import (
    create_prediction,
    get_prediction,
    get_all_predictions,
    update_prediction,
    delete_prediction)


@pytest.fixture
def db_session():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool)

    Base.metadata.create_all(bind=engine)

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine)

    db = TestingSessionLocal()

    try:
        yield db
    finally:
        db.close()
        engine.dispose()


def test_create_prediction(db_session):
    record = create_prediction(
        db_session,
        "request-001",
        "Malignant",
        0.98
        )

    assert record.id is not None
    assert record.prediction == "Malignant"
    assert record.probability == 0.98


def test_get_prediction(db_session):
    create_prediction(db_session, "request-002", "Benign", 0.95)

    record = get_prediction(db_session, "request-002")

    assert record is not None
    assert record.prediction == "Benign"


def test_get_all_predictions(db_session):
    create_prediction(db_session, "request-003", "Benign", 0.95)
    create_prediction(db_session, "request-004", "Malignant", 0.98)

    records = get_all_predictions(db_session)

    assert len(records) == 2


def test_update_prediction(db_session):
    create_prediction(db_session, "request-005", "Malignant", 0.98)

    record = update_prediction(
        db_session,
        "request-005",
        "Benign",
        0.95
        )

    assert record is not None
    assert record.prediction == "Benign"
    assert record.probability == 0.95



def test_delete_prediction(db_session):
    create_prediction(db_session, "request-006", "Benign", 0.95)

    result = delete_prediction(db_session, "request-006")

    assert result is True
    assert get_prediction(db_session, "request-006") is None
    
    
def test_create_prediction_rolls_back_on_duplicate_request_id(db_session):
    create_prediction(
        db_session,
        "duplicate-request",
        "Malignant",
        0.98,
    )

    with pytest.raises(IntegrityError):
        create_prediction(
            db_session,
            "duplicate-request",
            "Benign",
            0.95,
        )

    assert db_session.is_active

    record = get_prediction(
        db_session,
        "duplicate-request",
    )

    assert record is not None
    assert record.prediction == "Malignant"