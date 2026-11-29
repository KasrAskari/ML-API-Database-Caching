from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from database_caching.database import (
    get_db,
    check_database_connection,
)
from database_caching.cache import check_redis_connection
from database_caching.crud import get_all_predictions
from database_caching.services.model_loader import get_model
from database_caching.services.prediction_service import predict

from database_caching.api.schemas import (
    PredictionRequest,
    PredictionResponse,
    PredictionHistoryResponse,
    HealthResponse,
)

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
def health_check():
    try:
        get_model()
        model_loaded = True
    except Exception:
        model_loaded = False

    database_connected = check_database_connection()
    redis_connected = check_redis_connection()

    status = (
        "healthy"
        if model_loaded and database_connected and redis_connected
        else "degraded"
    )

    return HealthResponse(
        status=status,
        model_loaded=model_loaded,
        database_connected=database_connected,
        redis_connected=redis_connected,
    )


@router.post("/predict", response_model=PredictionResponse)
def create_prediction_endpoint(
    request: PredictionRequest,
    db: Session = Depends(get_db),
):
    try:
        return predict(
            db=db,
            features=request.features,
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from exc

    except SQLAlchemyError as exc:
        raise HTTPException(
            status_code=500,
            detail="Database operation failed.",
        ) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Prediction failed.",
        ) from exc


@router.get(
    "/predictions",
    response_model=list[PredictionHistoryResponse],
)
def prediction_history(
    db: Session = Depends(get_db),
):
    try:
        return get_all_predictions(db)

    except SQLAlchemyError as exc:
        raise HTTPException(
            status_code=500,
            detail="Could not retrieve prediction history.",
        ) from exc