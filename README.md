
# Project 06 – Database & Caching

A production-oriented Machine Learning API integrating **FastAPI, PostgreSQL, and Redis** to provide prediction services with persistent storage and caching.

## Overview

This project extends the Machine Learning Prediction API by introducing database persistence and caching capabilities.

It provides:

- ML model loading and prediction.
- PostgreSQL integration for prediction history.
- Redis integration for prediction caching.
- RESTful API endpoints using FastAPI.
- Input validation using Pydantic.
- Automated testing with Pytest.
- Docker Compose for infrastructure management.

## Architecture

```text
                  Client
                    |
                    v
              FastAPI Server
                    |
             Prediction Service
                    |
           +--------+--------+
           |                 |
           v                 v
       Redis Cache       ML Model
           |                 |
           |                 |
           +--------+--------+
                    |
                    v
                PostgreSQL
```

### Main Components

| Component      | Responsibility                  |
| -------------- | ------------------------------- |
| FastAPI        | REST API and request handling   |
| Scikit-learn   | Machine Learning predictions    |
| PostgreSQL     | Persistent prediction history   |
| SQLAlchemy     | Database ORM                    |
| Redis          | Prediction result caching       |
| Pydantic       | Request and response validation |
| Pytest         | Automated testing               |
| Docker Compose | Infrastructure management       |

## Tech Stack

- Python 3.12
- FastAPI
- Scikit-learn
- SQLAlchemy
- PostgreSQL 17
- Redis 7
- Pydantic
- Pytest
- Docker & Docker Compose

## Project Structure

```text
06-Database-and-Caching/
│
├── artifacts/
│   └── model.joblib
│
├── logs/
│
├── src/
│   └── database_caching/
│       ├── __init__.py
│       ├── config.py
│       ├── database.py
│       ├── models.py
│       ├── crud.py
│       ├── cache.py
│       │
│       ├── api/
│       │   ├── __init__.py
│       │   ├── routes.py
│       │   └── schemas.py
│       │
│       └── services/
│           ├── __init__.py
│           ├── model_loader.py
│           └── prediction_service.py
│
├── tests/
│   ├── test_api.py
│   ├── test_cache.py
│   ├── test_crud.py
│   ├── test_database.py
│   ├── test_model_loader.py
│   ├── test_prediction_service.py
│   └── test_schemas.py
│
├── .env
├── .env.example
├── .gitignore
├── docker-compose.yml
├── main.py
├── pyproject.toml
└── README.md
```

## Prerequisites

Make sure the following tools are installed:

- Python 3.12+
- Docker Desktop
- Docker Compose
- Git

## Installation & Setup

### 1. Clone the Repository

```bash
git clone <repository-url>
cd 06-Database-and-Caching
```

### 2. Create a Virtual Environment

```bash
python -m venv myaivenv
```

Activate it on Windows:

```powershell
.\myaivenv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
python -m pip install -e ".[dev]"
```

### 4. Configure Environment Variables

Create a `.env` file based on `.env.example`.

```env
DATABASE_URL=postgresql+psycopg://ai_user:ai_password@localhost:15432/prediction_db

REDIS_URL=redis://localhost:16379/0

CACHE_TTL=300
```

### 5. Prepare the ML Model

Place the trained model at:

```text
artifacts/model.joblib
```

The model artifact is required for prediction functionality.

### 6. Start Infrastructure Services

Make sure Docker Desktop is running.

```bash
docker compose up -d
```

This starts:

- PostgreSQL 17
- Redis 7

Check service status:

```bash
docker compose ps
```

### 7. Run the API

```bash
python -m uvicorn main:app --reload --host 127.0.0.1 --port 8500
```

API documentation:

- Swagger UI: http://127.0.0.1:8500/docs
- Health Check: http://127.0.0.1:8500/health

## API Endpoints

### 1. Health Check

`GET /health`

Checks the availability of:

- ML Model
- PostgreSQL
- Redis

Example response:

```json
{
  "status": "healthy",
  "model_loaded": true,
  "database_connected": true,
  "redis_connected": true
}
```

### 2. Prediction

`POST /predict`

Accepts exactly 30 numerical features and returns a prediction.

Example request:

```json
{
  "features": [0.0, 0.0, 0.0]
}
```

The example above is illustrative; a valid request must contain exactly 30 features.

The response includes:

- Prediction label
- Prediction value
- Class probabilities
- Request ID
- Database history ID
- Cache status

### 3. Prediction History

`GET /predictions`

Returns previously stored prediction records from PostgreSQL.

## Caching Strategy

Redis is used to cache prediction results.

- Cache keys are generated using SHA-256.
- Input features are normalized before key generation.
- Cache entries have a configurable TTL.
- Cache hits avoid repeated model inference.
- Every prediction request is independently recorded in PostgreSQL.

Default cache TTL:

```env
CACHE_TTL=300
```

## Database

PostgreSQL stores prediction history.

Each record contains:

- `id`
- `request_id`
- `prediction`
- `probability`
- `created_at`

SQLAlchemy handles database operations through the ORM.

## Testing

Run the complete test suite:

```bash
python -m pytest -v
```

Run a specific test module:

```bash
python -m pytest tests/test_api.py -v
```

The project currently includes **33 automated tests** covering:

- API endpoints
- Database operations
- CRUD functionality
- Redis caching
- Model loading
- Prediction service
- Pydantic schemas

## Shutdown

Stop the API server using:

```text
CTRL + C
```

Stop Docker services:

```bash
docker compose down
```

To remove Docker volumes and their persisted data:

```bash
docker compose down -v
```

**Warning:** The last command deletes the persisted PostgreSQL data.

## Project Goals

This project demonstrates practical AI Engineering concepts:

- Integrating Machine Learning models into backend services.
- Designing persistent storage for ML applications.
- Implementing caching to reduce repeated computation.
- Building modular and testable application architecture.
- Managing infrastructure using Docker Compose.

---

**Project:** Real World AI Engineering

**Module:** 06 – Database & Caching

**Status:** Development Completed – Final Review
