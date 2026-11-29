from fastapi import FastAPI
from database_caching.api.routes import router


app = FastAPI(
    title="AI Prediction API",
    description="ML prediction service with PostgreSQL and Redis caching.",
    version="1.0.0"
    )

app.include_router(router)