"""Data validation utilities for the Used Cars Price Prediction API.

This module provides comprehensive validation for car data inputs,
including field validation, business logic checks, and data sanitization.
"""

import re
from datetime import datetime
from typing import Any, Dict, List, Optional, Union
from enum import Enum

from pydantic import BaseModel, Field, field_validator, model_validator
from pydantic import ValidationError as PydanticValidationError

from .exceptions import (
    ValidationError,
    BusinessLogicError,
    handle_validation_error,
    handle_missing_field_error,
    handle_range_error,
    handle_enum_error
)
from ..models.schemas import AccidentHistory, CleanTitle


# Enums for categorical data
class FuelType(str, Enum):
    """Valid fuel types."""
    PETROL = "Petrol"
    DIESEL = "Diesel"
    CNG = "CNG"
    LPG = "LPG"
    ELECTRIC = "Electric"
    HYBRID = "Hybrid"


class SellerType(str, Enum):
    """Valid seller types."""
    INDIVIDUAL = "Individual"
    DEALER = "Dealer"
    TRUSTMARK_DEALER = "Trustmark Dealer"


class Transmission(str, Enum):
    """Valid transmission types."""
    MANUAL = "Manual"
    AUTOMATIC = "Automatic"


class OwnerType(str, Enum):
    """Valid owner types."""
    FIRST = "First Owner"
    SECOND = "Second Owner"
    THIRD = "Third Owner"
    FOURTH = "Fourth & Above Owner"
    TEST_DRIVE = "Test Drive Car"


# Validation constants
CURRENT_YEAR = datetime.now().year
MIN_YEAR = 1980
MAX_YEAR = CURRENT_YEAR + 1  # Allow next year models

MIN_KM_DRIVEN = 0
MAX_KM_DRIVEN = 1000000  # 1 million km

MIN_ENGINE_CC = 50  # Small motorcycles
MAX_ENGINE_CC = 8000  # Large trucks/supercars

MIN_MAX_POWER = 10  # Small engines
MAX_MAX_POWER = 2000  # High-performance vehicles

MIN_SEATS = 1
MAX_SEATS = 50  # Buses

MIN_MILEAGE = 1.0
MAX_MILEAGE = 50.0  # km/l

# Common car brands (for validation)
COMMON_BRANDS = {
    "Maruti", "Hyundai", "Honda", "Toyota", "Tata", "Mahindra", "Ford", "Chevrolet",
    "Renault", "Nissan", "Volkswagen", "Skoda", "BMW", "Mercedes-Benz", "Audi",
    "Jaguar", "Land Rover", "Volvo", "Jeep", "Kia", "MG", "Datsun", "Fiat",
    "Mitsubishi", "Isuzu", "Force", "Ashok Leyland", "Eicher", "Bajaj"
}


class CarDataInput(BaseModel):
    """Pydantic model for validating car input data - matches training data format."""
    
    brand: str = Field(
        ...,
        min_length=1,
        max_length=50,
        description="Car brand/manufacturer"
    )
    model: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="Car model"
    )
    model_year: int = Field(
        ...,
        ge=MIN_YEAR,
        le=MAX_YEAR,
        description=f"Model year ({MIN_YEAR}-{MAX_YEAR})"
    )
    milage: int = Field(
        ...,
        ge=MIN_KM_DRIVEN,
        le=MAX_KM_DRIVEN,
        description=f"Car mileage ({MIN_KM_DRIVEN}-{MAX_KM_DRIVEN:,})"
    )
    fuel_type: FuelType = Field(
        ...,
        description="Fuel type"
    )
    engine: Optional[str] = Field(
        None,
        max_length=100,
        description="Engine specifications"
    )
    transmission: Transmission = Field(
        ...,
        description="Transmission type"
    )
    ext_col: Optional[str] = Field(
        None,
        max_length=50,
        description="Exterior color"
    )
    int_col: Optional[str] = Field(
        None,
        max_length=50,
        description="Interior color"
    )
    accident: AccidentHistory = Field(
        ...,
        description="Accident history"
    )
    clean_title: CleanTitle = Field(
        ...,
        description="Clean title status"
    )
    # Optional fields for training data
    price: Optional[float] = Field(
        None,
        gt=0,
        description="Car price (for training data)"
    )
    
    class Config:
        """Pydantic configuration."""
        use_enum_values = True
        validate_assignment = True
        extra = "forbid"  # Reject unknown fields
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
    
    @field_validator('brand', 'model')
    @classmethod
    def validate_text_fields(cls, v):
        """Validate brand and model fields."""
        if not v or not v.strip():
            raise ValueError("Field cannot be empty")
        
        # Remove extra whitespace
        v = re.sub(r'\s+', ' ', v.strip())
        
        # Check for valid characters (letters, numbers, spaces, common punctuation)
        if not re.match(r'^[a-zA-Z0-9\s\-\.\(\)\+]+$', v):
            raise ValueError("Field contains invalid characters")
        
        return v.title()  # Capitalize for consistency
    
    @field_validator('milage')
    @classmethod
    def validate_milage(cls, v):
        """Validate car mileage."""
        if v < 0:
            raise ValueError("Mileage cannot be negative")
        if v > 500000:  # 500k miles seems excessive
            raise ValueError("Mileage seems unusually high")
        
        return v
    
    @field_validator('engine')
    @classmethod
    def validate_engine(cls, v):
        """Validate engine specification."""
        if v is None:
            return v
        
        # Remove extra whitespace
        v = v.strip()
        if not v:
            return None
        
        return v
    
    @field_validator('ext_col', 'int_col')
    @classmethod
    def validate_colors(cls, v):
        """Validate color fields."""
        if v is None:
            return v
        
        v = v.strip()
        if not v:
            return None
        
        # Check for valid characters
        if not re.match(r'^[a-zA-Z0-9\s\-\/]+$', v):
            raise ValueError("Color contains invalid characters")
        
        return v.title()  # Capitalize for consistency
    
    @model_validator(mode='after')
    def validate_consistency(self):
        """Validate consistency across fields."""
        # Check if electric car has appropriate specifications
        if self.fuel_type == FuelType.ELECTRIC:
            if self.engine is not None:
                raise ValueError("Electric cars should not have engine specifications")
        
        # Check year vs mileage consistency
        if self.model_year and self.milage:
            car_age = CURRENT_YEAR - self.model_year
            if car_age > 0:
                avg_miles_per_year = self.milage / car_age
                if avg_miles_per_year > 30000:  # Very high usage
                    # Allow but could be flagged for review
                    pass
        
        return self


class BatchCarDataInput(BaseModel):
    """Model for batch prediction requests."""
    
    cars: List[CarDataInput] = Field(
        ...,
        min_items=1,
        max_items=100,  # Limit batch size
        description="List of cars for batch prediction"
    )
    
    class Config:
        """Pydantic configuration."""
        json_schema_extra = {
            "example": {
                "cars": [
                    {
                        "name": "Maruti Swift Dzire VDI",
                        "year": 2014,
                        "km_driven": 145500,
                        "fuel": "Diesel",
                        "seller_type": "Individual",
                        "transmission": "Manual",
                        "owner": "First Owner",
                        "mileage": 23.4,
                        "engine": 1248,
                        "max_power": 74.0,
                        "seats": 5
                    }
                ]
            }
        }


# Validation utility functions

def validate_car_data(data: Dict[str, Any]) -> CarDataInput:
    """Validate car data and return validated model.
    
    Args:
        data: Raw car data dictionary
        
    Returns:
        Validated CarDataInput model
        
    Raises:
        ValidationError: If validation fails
    """
    try:
        return CarDataInput(**data)
    except PydanticValidationError as e:
        # Convert Pydantic validation errors to our custom format
        errors = []
        for error in e.errors():
            field = '.'.join(str(loc) for loc in error['loc'])
            message = error['msg']
            errors.append(f"{field}: {message}")
        
        raise ValidationError(
            detail=f"Validation failed: {'; '.join(errors)}",
            context={"validation_errors": e.errors()}
        )


def validate_batch_car_data(data: Dict[str, Any]) -> BatchCarDataInput:
    """Validate batch car data.
    
    Args:
        data: Raw batch data dictionary
        
    Returns:
        Validated BatchCarDataInput model
        
    Raises:
        ValidationError: If validation fails
    """
    try:
        return BatchCarDataInput(**data)
    except PydanticValidationError as e:
        errors = []
        for error in e.errors():
            field = '.'.join(str(loc) for loc in error['loc'])
            message = error['msg']
            errors.append(f"{field}: {message}")
        
        raise ValidationError(
            detail=f"Batch validation failed: {'; '.join(errors)}",
            context={"validation_errors": e.errors()}
        )


def sanitize_car_name(name: str) -> str:
    """Sanitize car name for processing.
    
    Args:
        name: Raw car name
        
    Returns:
        Sanitized car name
    """
    if not name:
        return ""
    
    # Remove extra whitespace and normalize
    name = re.sub(r'\s+', ' ', name.strip())
    
    # Convert to title case for consistency
    name = name.title()
    
    # Fix common abbreviations
    replacements = {
        ' Vdi ': ' VDI ',
        ' Tdi ': ' TDI ',
        ' Cng ': ' CNG ',
        ' Lpg ': ' LPG ',
        ' Abs ': ' ABS ',
        ' Suv ': ' SUV ',
        ' Mpv ': ' MPV ',
    }
    
    for old, new in replacements.items():
        name = name.replace(old, new)
    
    return name


def extract_brand_from_name(name: str) -> Optional[str]:
    """Extract brand from car name.
    
    Args:
        name: Car name
        
    Returns:
        Extracted brand or None
    """
    if not name:
        return None
    
    # Split name and check first word against known brands
    words = name.split()
    if not words:
        return None
    
    first_word = words[0]
    
    # Check exact match
    if first_word in COMMON_BRANDS:
        return first_word
    
    # Check case-insensitive match
    for brand in COMMON_BRANDS:
        if first_word.lower() == brand.lower():
            return brand
    
    return first_word  # Return first word even if not in known brands


def validate_prediction_input(data: Dict[str, Any]) -> Dict[str, Any]:
    """Validate and prepare data for prediction.
    
    Args:
        data: Raw input data
        
    Returns:
        Validated and processed data
        
    Raises:
        ValidationError: If validation fails
        BusinessLogicError: If business rules are violated
    """
    # Validate using Pydantic model
    validated_data = validate_car_data(data)
    
    # Convert to dictionary for further processing
    result = validated_data.dict()
    
    # Additional business logic validation
    
    # Check for reasonable price expectations (if price provided for training data)
    if result.get('price'):
        price = result['price']
        model_year = result['model_year']
        car_age = CURRENT_YEAR - model_year
        
        # Very basic price sanity check
        if price > 10000000:  # 10 million
            raise BusinessLogicError(
                "Price seems unreasonably high",
                rule="max_price_check",
                context={"price": price}
            )
        
        if car_age > 20 and price > 1000000:  # 1 million for 20+ year old car
            raise BusinessLogicError(
                "Price seems high for an old car",
                rule="old_car_price_check",
                context={"price": price, "car_age": car_age}
            )
    
    return result


def get_validation_schema() -> Dict[str, Any]:
    """Get the JSON schema for car data validation.
    
    Returns:
        JSON schema dictionary
    """
    return CarDataInput.schema()


def get_example_car_data() -> Dict[str, Any]:
    """Get example car data for API documentation.
    
    Returns:
        Example car data dictionary
    """
    return {
        "brand": "Toyota",
        "model": "Camry",
        "model_year": 2020,
        "milage": 45000,
        "fuel_type": "Gasoline",
        "engine": "2.5L 203.0HP",
        "transmission": "A/T",
        "ext_col": "White",
        "int_col": "Black",
        "accident": "None reported",
        "clean_title": "Yes"
    }