"""Prediction models for the Used Car Price Prediction API.

This module re-exports prediction-related models from schemas.py
to maintain backward compatibility and organize imports.
"""

from .schemas import (
    CarPredictionRequest,
    BatchPredictionRequest,
    PredictionResult,
    CarPredictionResponse as PredictionResponse,
    BatchPredictionResponse,
    FuelType,
    TransmissionType,
    AccidentHistory,
    CleanTitle
)

__all__ = [
    "CarPredictionRequest",
    "BatchPredictionRequest", 
    "PredictionResult",
    "PredictionResponse",
    "BatchPredictionResponse",
    "FuelType",
    "TransmissionType",
    "AccidentHistory",
    "CleanTitle"
]