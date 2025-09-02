"""Data models and schemas"""

from .schemas import (
    CarPredictionRequest,
    CarPredictionResponse,
    BatchPredictionRequest,
    BatchPredictionResponse,
    PredictionResult,
    HealthCheckResponse,
    ErrorResponse,
    FuelType,
    TransmissionType,
    AccidentHistory,
    CleanTitle,
    HealthStatus
)

__all__ = [
    "CarPredictionRequest",
    "CarPredictionResponse",
    "BatchPredictionRequest",
    "BatchPredictionResponse",
    "PredictionResult",
    "HealthCheckResponse",
    "ErrorResponse",
    "FuelType",
    "TransmissionType",
    "AccidentHistory",
    "CleanTitle",
    "HealthStatus"
]