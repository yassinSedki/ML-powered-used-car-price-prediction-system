import uuid
import time
from datetime import datetime
from typing import List, Dict, Any

from fastapi import APIRouter, Depends, Request
from app.core.exceptions import ServiceUnavailableError, ValidationError, PredictionError
from app.core.validation import validate_prediction_input, validate_batch_car_data
from app.models.prediction import (
    CarPredictionRequest,
    PredictionResponse,
    BatchPredictionRequest,
    BatchPredictionResponse
)
from app.services.model_service import ModelService, get_model_service
from app.core.logging import get_logger
from app.core.config import get_settings
from fastapi import BackgroundTasks

settings = get_settings()
router = APIRouter(prefix="/predictions", tags=["predictions"])
logger = get_logger(__name__)

@router.post(
    "/predict",
    response_model=PredictionResponse,
    summary="Predict car price",
    description="Predict the price of a single car based on its features with comprehensive validation",
    responses={
        200: {"description": "Successful prediction"},
        400: {"description": "Invalid input data"},
        422: {"description": "Validation error"},
        500: {"description": "Prediction error"},
        503: {"description": "Model service unavailable"}
    }
)
async def predict_car_price(
    car_data: Dict[str, Any],
    http_request: Request,
    model_svc: ModelService = Depends(get_model_service)
) -> PredictionResponse:
    """Predict the price of a single car with comprehensive validation"""
    
    request_id = getattr(http_request.scope, 'request_id', str(uuid.uuid4()))
    start_time = time.time()
    
    try:
        # Validate and process input data
        validated_data = validate_prediction_input(car_data)
        
        logger.info(
            f"Processing prediction request {request_id} for {validated_data.get('name', 'unknown car')}"
        )
        
        # Create prediction request from validated data (now matches training format)
        prediction_request = CarPredictionRequest(**validated_data)
        
        # Make prediction
        result = await model_svc.predict(prediction_request)
        
        # Calculate processing time
        processing_time = (time.time() - start_time) * 1000
        
        response = PredictionResponse(
            success=True,
            result=result,
            error=None,
            request_id=request_id,
            processing_time_ms=processing_time
        )
        
        logger.info(
            f"Prediction completed for request {request_id}: ${result.predicted_price:.2f}"
        )
        
        return response
        
    except ValidationError as e:
        processing_time = (time.time() - start_time) * 1000
        logger.warning(f"Validation error for request {request_id}: {e.detail}")
        raise e  # Let error handler format the response
        
    except Exception as e:
        processing_time = (time.time() - start_time) * 1000
        logger.error(f"Prediction error for request {request_id}: {str(e)}")
        
        raise PredictionError(
            detail=f"Failed to predict car price: {str(e)}",
            input_data=car_data,
            original_error=e
        )

@router.post(
    "/predict/batch",
    response_model=BatchPredictionResponse,
    summary="Predict multiple car prices",
    description="Predict prices for multiple cars in a single request with comprehensive validation",
    responses={
        200: {"description": "Batch prediction completed"},
        400: {"description": "Invalid input data"},
        422: {"description": "Validation error"},
        500: {"description": "Prediction error"},
        503: {"description": "Model service unavailable"}
    }
)
async def predict_batch_car_prices(
    batch_data: Dict[str, Any],
    http_request: Request,
    model_svc: ModelService = Depends(get_model_service)
) -> BatchPredictionResponse:
    """Predict prices for multiple cars with comprehensive validation"""
    
    request_id = getattr(http_request.scope, 'request_id', str(uuid.uuid4()))
    start_time = time.time()
    
    try:
        # Validate batch input data
        validated_batch = validate_batch_car_data(batch_data)
        
        logger.info(
            f"Processing batch prediction request {request_id} for {len(validated_batch.cars)} cars"
        )
        
        results = []
        failed_predictions = []
        
        for i, car_data in enumerate(validated_batch.cars):
            try:
                # Validate and process individual car data
                validated_car = validate_prediction_input(car_data.dict())
                
                # Create prediction request from validated data (now matches training format)
                prediction_request = CarPredictionRequest(**validated_car)
                
                result = await model_svc.predict(prediction_request)
                results.append(result)
                
            except (ValidationError, PredictionError) as e:
                error_detail = {
                    "index": i,
                    "car": {
                        "name": car_data.name,
                        "year": car_data.year
                    },
                    "error": str(e),
                    "error_code": getattr(e, 'error_code', 'UNKNOWN_ERROR'),
                    "timestamp": datetime.utcnow().isoformat()
                }
                failed_predictions.append(error_detail)
                
                logger.warning(
                    f"Failed to predict for car {i} in batch {request_id}: {str(e)}"
                )
                
            except Exception as e:
                error_detail = {
                    "index": i,
                    "car": {
                        "name": getattr(car_data, 'name', 'unknown'),
                        "year": getattr(car_data, 'year', 'unknown')
                    },
                    "error": f"Unexpected error: {str(e)}",
                    "error_code": "UNEXPECTED_ERROR",
                    "timestamp": datetime.utcnow().isoformat()
                }
                failed_predictions.append(error_detail)
                
                logger.error(
                    f"Unexpected error for car {i} in batch {request_id}: {str(e)}"
                )
        
        # Calculate processing time
        processing_time = (time.time() - start_time) * 1000
        
        response = BatchPredictionResponse(
            success=len(failed_predictions) == 0,
            results=results,
            failed_predictions=failed_predictions,
            total_processed=len(validated_batch.cars),
            successful_predictions=len(results),
            failed_count=len(failed_predictions),
            request_id=request_id,
            processing_time_ms=processing_time
        )
        
        logger.info(
            f"Batch prediction completed for request {request_id}: "
            f"{len(results)} successful, {len(failed_predictions)} failed"
        )
        
        return response
        
    except ValidationError as e:
        processing_time = (time.time() - start_time) * 1000
        logger.warning(f"Batch validation error for request {request_id}: {e.detail}")
        raise e  # Let error handler format the response
        
    except Exception as e:
        processing_time = (time.time() - start_time) * 1000
        logger.error(f"Batch prediction error for request {request_id}: {str(e)}")
        
        raise PredictionError(
            detail=f"Batch prediction failed: {str(e)}",
            input_data=batch_data,
            original_error=e
        )

@router.get(
    "/model/info",
    summary="Get model information",
    description="Get information about the currently loaded model",
    responses={
        200: {"description": "Model information retrieved"},
        503: {"description": "Model service unavailable"}
    }
)
async def get_model_info(
    model_svc: ModelService = Depends(get_model_service)
) -> Dict[str, Any]:
    """Get information about the loaded model"""
    
    try:
        info = model_svc.get_model_info()
        logger.info("Model info requested")
        return info
        
    except Exception as e:
        logger.error(f"Failed to get model info: {str(e)}")
        raise ServiceUnavailableError(
            detail=f"Failed to retrieve model information: {str(e)}",
            service_name="model_service"
        )

@router.post(
    "/model/reload",
    summary="Reload model",
    description="Reload the prediction model (admin only)",
    responses={
        200: {"description": "Model reloaded successfully"},
        500: {"description": "Model reload failed"}
    }
)
async def reload_model(
    background_tasks: BackgroundTasks,
    model_svc: ModelService = Depends(get_model_service)
) -> Dict[str, str]:
    """Reload the prediction model"""
    
    try:
        logger.info("Model reload requested")
        
        # Reload model in background
        success = await model_svc.load_model()
        
        if success:
            logger.info("Model reloaded successfully")
            return {"message": "Model reloaded successfully"}
        else:
            logger.error("Model reload failed")
            raise ServiceUnavailableError(
                detail="Failed to reload model",
                service_name="model_service"
            )
            
    except Exception as e:
        logger.error(f"Model reload error: {str(e)}")
        raise ServiceUnavailableError(
            detail=f"Model reload failed: {str(e)}",
            service_name="model_service"
        )

@router.get(
    "/examples",
    summary="Get prediction examples",
    description="Get example requests for testing the prediction API",
    responses={
        200: {"description": "Example requests retrieved"}
    }
)
async def get_prediction_examples() -> Dict[str, Any]:
    """Get example prediction requests"""
    
    examples = {
        "single_prediction": {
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
        },
        "batch_prediction": {
            "cars": [
                {
                    "brand": "Honda",
                    "model": "Civic",
                    "model_year": 2019,
                    "milage": 35000,
                    "fuel_type": "Petrol",
                    "engine": "1.5L 174.0HP",
                    "transmission": "CVT",
                    "ext_col": "Blue",
                    "int_col": "Gray",
                    "accident": "None reported",
                    "clean_title": "Yes"
                },
                {
                    "brand": "BMW",
                    "model": "3 Series",
                    "model_year": 2021,
                    "milage": 25000,
                    "fuel_type": "Petrol",
                    "engine": "2.0L 255.0HP",
                    "transmission": "Automatic",
                    "ext_col": "Black",
                    "int_col": "Black",
                    "accident": "None reported",
                    "clean_title": "Yes"
                }
            ]
        },
        "fuel_types": ["Petrol", "Diesel", "CNG", "LPG", "Electric", "Hybrid"],
        "transmission_types": ["Automatic", "Manual", "CVT", "Other"],
        "accident_options": ["None reported", "At least 1 accident or damage reported", "Unknown"],
        "clean_title_options": ["Yes", "No"]
    }
    
    return examples