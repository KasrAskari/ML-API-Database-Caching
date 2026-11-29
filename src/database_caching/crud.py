from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from database_caching.models import PredictionHistory


def create_prediction(
    db: Session,
    request_id: str,
    prediction: str,
    probability: float) -> PredictionHistory:
    """Create and persist a prediction history record."""

    try:
        db_prediction = PredictionHistory(
            request_id=request_id,
            prediction=prediction,
            probability=probability,
        )

        db.add(db_prediction)
        db.commit()
        db.refresh(db_prediction)

        return db_prediction

    except SQLAlchemyError:
        db.rollback()
        raise

def get_prediction(
    db: Session,
    request_id: str) -> PredictionHistory | None:
    
    """Retrieve a prediction by request ID."""

    statement = select(PredictionHistory).where(
        PredictionHistory.request_id == request_id)

    return db.scalar(statement)


def get_all_predictions(
    db: Session) -> list[PredictionHistory]:
    
    """Retrieve all prediction history records."""

    statement = select(PredictionHistory).order_by(
        PredictionHistory.created_at.desc())

    return list(db.scalars(statement).all())


def update_prediction(
    db: Session,
    request_id: str,
    prediction: str,
    probability: float) -> PredictionHistory | None:
    """Update an existing prediction record."""

    try:
        db_prediction = get_prediction(db, request_id)

        if db_prediction is None:
            return None

        db_prediction.prediction = prediction
        db_prediction.probability = probability

        db.commit()
        db.refresh(db_prediction)

        return db_prediction

    except SQLAlchemyError:
        db.rollback()
        raise


def delete_prediction(
    db: Session,
    request_id: str,
) -> bool:
    """Delete a prediction record by request ID."""

    try:
        db_prediction = get_prediction(db, request_id)

        if db_prediction is None:
            return False

        db.delete(db_prediction)
        db.commit()

        return True

    except SQLAlchemyError:
        db.rollback()
        raise