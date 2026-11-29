# ML Prediction API with PostgreSQL and Redis

A production-oriented Machine Learning Prediction API built with **FastAPI**, **PostgreSQL**, and **Redis**. This project extends a traditional ML model-serving application with persistent prediction history, caching, database integration, and automated testing.

## Overview

This project provides a REST API for making predictions using a pre-trained Machine Learning model.

It combines three main components:

- **FastAPI:** Handles HTTP requests and exposes prediction endpoints.
- **PostgreSQL:** Stores prediction history and related metadata.
- **Redis:** Caches prediction results to reduce repeated model inference.

The application is containerized at the infrastructure level using Docker Compose, while the FastAPI application runs locally in the current version.

## Key Features

- Machine Learning inference using a pre-trained Scikit-learn model.
- REST API built with FastAPI.
- PostgreSQL integration using SQLAlchemy ORM.
- Redis caching with configurable TTL.
- Persistent prediction history.
- Automatic database table creation.
- Input validation using Pydantic.
- Health-check endpoint for application dependencies.
- Docker Compose configuration for PostgreSQL and Redis.
- Automated testing with Pytest.

## Architecture

```text
                  Client
                    |
                    v
               FastAPI API
                    |
                    v
             Prediction Service
                    |
          +---------+---------+
          |                   |
          v                   v
       Redis Cache         ML Model
          |                   |
          |                   |
          +---------+---------+
                    |
                    v
               PostgreSQL
                    |
                    v
            Prediction History
```

**Prediction workflow:**

1. The client sends a prediction request containing 30 numerical features.
2. The API validates the input.
3. The prediction service generates a cache key.
4. Redis is checked for an existing prediction result.
5. If a cache hit occurs, the cached result is reused.
6. Otherwise, the ML model generates a prediction.
7. The result is stored in Redis.
8. Prediction history is recorded in PostgreSQL.
9. The API returns the prediction response.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| FastAPI | REST API framework |
| Scikit-learn | Machine Learning inference |
| PostgreSQL | Relational database |
| SQLAlchemy | Database ORM |
| Redis | Caching |
| Docker Compose | Infrastructure management |
| Pydantic | Data validation |
| Pytest | Automated testing |
| NumPy | Numerical operations |
| Joblib | Model loading |

## Project Structure

```text
ML-Prediction-API-with-PostgreSQL-and-Redis/
│
├── artifacts/
│   └── model.joblib
│
├── src/
│   └── database_caching/
│       ├── api/
│       │   ├── routes.py
│       │   └── schemas.py
│       │
│       ├── services/
│       │   ├── model_loader.py
│       │   └── prediction_service.py
│       │
│       ├── cache.py
│       ├── config.py
│       ├── crud.py
│       ├── database.py
│       └── models.py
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
- Git
- A Python virtual environment

## Installation

### 1. Clone the repository

```bash
git clone <repository-url>
cd ML-Prediction-API-with-PostgreSQL-and-Redis
```

### 2. Create and activate a virtual environment

Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

### 4. Configure environment variables

Create a `.env` file based on `.env.example`:

```powershell
Copy-Item .env.example .env
```

Update the PostgreSQL password and ensure that `POSTGRES_PASSWORD` and the credentials inside `DATABASE_URL` match.

Never commit your actual `.env` file.

## Running the Infrastructure

Start PostgreSQL and Redis:

```powershell
docker compose up -d
```

Check container status:

```powershell
docker compose ps
```

Both services should report a healthy status.

### Default Ports

| Service | Host Port | Container Port |
|---|---:|---:|
| PostgreSQL | 15432 | 5432 |
| Redis | 16379 | 6379 |

## Running the API

Start the FastAPI application:

```powershell
python -m uvicorn main:app --reload --host 127.0.0.1 --port 8500
```

The API will be available at:

```text
http://127.0.0.1:8500
```

Interactive API documentation:

```text
http://127.0.0.1:8500/docs
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Checks application and dependency health |
| POST | `/predict` | Generates an ML prediction |
| GET | `/predictions` | Retrieves prediction history |

### Health Check

```http
GET /health
```

Example response:

```json
{
  "status": "healthy",
  "model_loaded": true,
  "database_connected": true,
  "redis_connected": true
}
```

### Make a Prediction

```http
POST /predict
```

Request body:

```json
{
  "features": [
    17.99, 10.38, 122.8, 1001.0, 0.1184,
    0.2776, 0.3001, 0.1471, 0.2419, 0.07871
  ]
}
```

**Important:** The API requires exactly 30 numerical features. The shortened JSON above is illustrative only and is not a valid request. Use the Swagger documentation to provide all 30 features.

Example response structure:

```json
{
  "request_id": "unique-request-id",
  "history_id": 1,
  "prediction": "Malignant",
  "prediction_value": 0,
  "probability": 0.99,
  "probabilities": {
    "malignant": 0.99,
    "benign": 0.01
  },
  "cached": false
}
```

The numerical values above are illustrative.

### Prediction History

```http
GET /predictions
```

Returns previously recorded predictions from PostgreSQL.

## Database Design

The application uses a `prediction_history` table.

| Column | Type | Description |
|---|---|---|
| id | Integer | Primary key |
| request_id | String | Unique request identifier |
| prediction | String | Predicted class |
| probability | Float | Prediction confidence |
| created_at | DateTime | Prediction timestamp |

## Caching Strategy

Redis is used to cache prediction results.

- Cache keys are generated using SHA-256.
- Identical feature inputs reuse cached inference results.
- Cache expiration is configurable through `CACHE_TTL`.
- Prediction history is recorded in PostgreSQL for every successful request, including cache hits.

Default cache TTL: **300 seconds**.

## Running Tests

Run the complete test suite:

```powershell
python -m pytest -v
```

The project currently includes **35 automated tests** covering:

- API endpoints
- Redis operations
- Database CRUD operations
- Database session management
- Model loading
- Prediction service
- Input and response schemas

Latest verified result: **35/35 tests passed**.

## Shutting Down

Stop the containers:

```powershell
docker compose down
```

To remove containers and their persistent volumes:

```powershell
docker compose down -v
```

**Warning:** The second command permanently deletes the PostgreSQL and Redis data stored in their Docker volumes.

## Project Goals

This project demonstrates practical AI Engineering concepts beyond model training, including:

- Building an ML inference service.
- Designing modular backend architecture.
- Integrating relational databases.
- Implementing caching strategies.
- Managing infrastructure with Docker Compose.
- Validating application behavior through automated tests.

## Future Improvements

Potential extensions include:

- Dockerizing the FastAPI application.
- Production-grade configuration management.
- Structured logging and monitoring.
- API authentication and authorization.
- Database migrations with Alembic.
- CI/CD automation.
- Deployment to a cloud environment.

## License

This project is licensed under the [MIT License](LICENSE).

You are free to use, modify, and distribute this software, subject to the terms and conditions of the MIT License.
