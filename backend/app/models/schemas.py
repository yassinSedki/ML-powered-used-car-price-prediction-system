from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict, Any
from enum import Enum
from datetime import datetime

# Enums for categorical fields
class FuelType(str, Enum):
    """Fuel type options"""
    PETROL = "Petrol"
    DIESEL = "Diesel"
    CNG = "CNG"
    LPG = "LPG"
    ELECTRIC = "Electric"
    HYBRID = "Hybrid"

class TransmissionType(str, Enum):
    """Transmission type options"""
    AUTOMATIC = "Automatic"
    MANUAL = "Manual"
    CVT = "CVT"
    OTHER = "Other"

class AccidentHistory(str, Enum):
    """Accident history options"""
    NONE = "None reported"
    AT_LEAST_1 = "At least 1 accident or damage reported"
    UNKNOWN = "Unknown"

class CleanTitle(str, Enum):
    """Clean title options"""
    YES = "Yes"
    NO = "No"

# Request schemas
class CarPredictionRequest(BaseModel):
    """Schema for car price prediction request"""
    
    # Basic car information
    brand: str = Field(..., description="Car brand/manufacturer", example="Toyota")
    model: str = Field(..., description="Car model", example="Camry")
    model_year: int = Field(
        ..., 
        ge=1990, 
        le=2025, 
        description="Model year of the car", 
        example=2020
    )
    
    # Car specifications
    milage: int = Field(
        ..., 
        ge=0, 
        le=500000, 
        description="Car mileage in miles", 
        example=45000
    )
    fuel_type: FuelType = Field(..., description="Type of fuel", example=FuelType.PETROL)
    engine: Optional[str] = Field(
        None, 
        description="Engine specifications (e.g., '2.5L 203.0HP')", 
        example="2.5L 203.0HP"
    )
    transmission: TransmissionType = Field(
        ..., 
        description="Transmission type", 
        example=TransmissionType.AUTOMATIC
    )
    
    # Car condition
    ext_col: Optional[str] = Field(
        None, 
        description="Exterior color", 
        example="White"
    )
    int_col: Optional[str] = Field(
        None, 
        description="Interior color", 
        example="Black"
    )
    accident: AccidentHistory = Field(
        ..., 
        description="Accident history", 
        example=AccidentHistory.NONE
    )
    clean_title: CleanTitle = Field(
        ..., 
        description="Whether the car has a clean title", 
        example=CleanTitle.YES
    )
    
    @validator('brand', 'model')
    def validate_text_fields(cls, v):
        """Validate text fields are not empty and reasonable length"""
        if not v or not v.strip():
            raise ValueError('Field cannot be empty')
        if len(v.strip()) > 50:
            raise ValueError('Field too long (max 50 characters)')
        return v.strip().title()
    
    @validator('engine')
    def validate_engine(cls, v):
        """Validate engine specification format"""
        if v is None:
            return v
        v = v.strip()
        if len(v) > 100:
            raise ValueError('Engine specification too long (max 100 characters)')
        return v
    
    @validator('ext_col', 'int_col')
    def validate_colors(cls, v):
        """Validate color fields"""
        if v is None:
            return v
        v = v.strip()
        if len(v) > 30:
            raise ValueError('Color name too long (max 30 characters)')
        return v.title()
    
    class Config:
        json_schema_extra = {
            "example": {
                "brand": "Toyota",
                "model": "Camry",
                "model_year": 2020,
                "milage": 45000,
                "fuel_type": "Petrol",
                "engine": "2.5L 203.0HP",
                "transmission": "Automatic",
                "ext_col": "White",
                "int_col": "Black",
                "accident": "None reported",
                "clean_title": "Yes"
            }
        }

class BatchPredictionRequest(BaseModel):
    """Schema for batch prediction requests"""
    
    cars: List[CarPredictionRequest] = Field(
        ..., 
        min_items=1, 
        max_items=100, 
        description="List of cars to predict prices for"
    )
    
    @validator('cars')
    def validate_batch_size(cls, v):
        """Validate batch size is within limits"""
        if len(v) > 100:
            raise ValueError('Batch size cannot exceed 100 cars')
        return v

# Response schemas
class PredictionResult(BaseModel):
    """Schema for individual prediction result"""
    
    predicted_price: float = Field(..., description="Predicted car price in USD")
    confidence_interval: Optional[Dict[str, float]] = Field(
        None, 
        description="Confidence interval for the prediction"
    )
    model_version: str = Field(..., description="Version of the model used")
    prediction_timestamp: datetime = Field(..., description="When the prediction was made")
    
    class Config:
        json_schema_extra = {
            "example": {
                "predicted_price": 25750.50,
                "confidence_interval": {
                    "lower": 23500.00,
                    "upper": 28000.00
                },
                "model_version": "1.0.0",
                "prediction_timestamp": "2024-01-15T10:30:00Z"
            }
        }

class CarPredictionResponse(BaseModel):
    """Schema for car price prediction response"""
    
    success: bool = Field(..., description="Whether the prediction was successful")
    result: Optional[PredictionResult] = Field(None, description="Prediction result")
    error: Optional[str] = Field(None, description="Error message if prediction failed")
    request_id: Optional[str] = Field(None, description="Unique request identifier")
    processing_time_ms: float = Field(..., description="Processing time in milliseconds")
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "result": {
                    "predicted_price": 25750.50,
                    "confidence_interval": {
                        "lower": 23500.00,
                        "upper": 28000.00
                    },
                    "model_version": "1.0.0",
                    "prediction_timestamp": "2024-01-15T10:30:00Z"
                },
                "error": None,
                "request_id": "req_123456789",
                "processing_time_ms": 45.2
            }
        }

class BatchPredictionResponse(BaseModel):
    """Schema for batch prediction response"""
    
    success: bool = Field(..., description="Whether the batch prediction was successful")
    results: List[PredictionResult] = Field(..., description="List of prediction results")
    failed_predictions: List[Dict[str, Any]] = Field(
        default_factory=list, 
        description="List of failed predictions with error details"
    )
    total_processed: int = Field(..., description="Total number of cars processed")
    successful_predictions: int = Field(..., description="Number of successful predictions")
    failed_count: int = Field(..., description="Number of failed predictions")
    request_id: Optional[str] = Field(None, description="Unique request identifier")
    processing_time_ms: float = Field(..., description="Total processing time in milliseconds")

# Health check schemas
class HealthStatus(str, Enum):
    """Health status options"""
    HEALTHY = "healthy"
    UNHEALTHY = "unhealthy"
    DEGRADED = "degraded"

class ComponentHealth(BaseModel):
    """Health status of individual component"""
    
    status: HealthStatus = Field(..., description="Component health status")
    message: Optional[str] = Field(None, description="Additional health information")
    last_check: datetime = Field(..., description="Last health check timestamp")
    response_time_ms: Optional[float] = Field(None, description="Component response time")

class HealthCheckResponse(BaseModel):
    """Schema for health check response"""
    
    status: HealthStatus = Field(..., description="Overall system health status")
    timestamp: datetime = Field(..., description="Health check timestamp")
    version: str = Field(..., description="API version")
    uptime_seconds: float = Field(..., description="System uptime in seconds")
    components: Dict[str, ComponentHealth] = Field(
        ..., 
        description="Health status of individual components"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "status": "healthy",
                "timestamp": "2024-01-15T10:30:00Z",
                "version": "1.0.0",
                "uptime_seconds": 3600.5,
                "components": {
                    "model": {
                        "status": "healthy",
                        "message": "Model loaded and ready",
                        "last_check": "2024-01-15T10:30:00Z",
                        "response_time_ms": 12.5
                    },
                    "database": {
                        "status": "healthy",
                        "message": "Connection established",
                        "last_check": "2024-01-15T10:30:00Z",
                        "response_time_ms": 8.2
                    }
                }
            }
        }

# Error schemas
class ErrorResponse(BaseModel):
    """Schema for error responses"""
    
    error: str = Field(..., description="Error type")
    message: str = Field(..., description="Error message")
    details: Optional[Dict[str, Any]] = Field(None, description="Additional error details")
    request_id: Optional[str] = Field(None, description="Request identifier")
    timestamp: datetime = Field(..., description="Error timestamp")
    
    class Config:
        json_schema_extra = {
            "example": {
                "error": "ValidationError",
                "message": "Invalid input data provided",
                "details": {
                    "field": "model_year",
                    "issue": "Year must be between 1990 and 2025"
                },
                "request_id": "req_123456789",
                "timestamp": "2024-01-15T10:30:00Z"
            }
        }