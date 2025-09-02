from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import logging
from typing import Dict, Any
import time
from datetime import datetime
import uvicorn

# Import configurations and services
from app.core.config import get_settings
from app.core.logging import setup_logging
from app.core.error_handlers import setup_error_handlers, RequestIDMiddleware
from app.services.model_service import model_service
from app.api import api_router
from app.models.schemas import ErrorResponse

# Get settings
settings = get_settings()

# Setup logging
setup_logging()
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifespan events"""
    # Startup
    logger.info("Starting up the Used Car Price Prediction API...")
    
    # Load the ML model
    try:
        success = await model_service.load_model()
        if success:
            logger.info("Model loaded successfully")
        else:
            logger.error("Failed to load model - API will start but predictions will not work")
    except Exception as e:
        logger.error(f"Failed to load model: {e}")
    
    yield
    
    # Shutdown
    logger.info("Shutting down the application...")
    try:
        await model_service.cleanup()
        logger.info("Model service cleanup completed")
    except Exception as e:
        logger.error(f"Error during cleanup: {e}")

# Create FastAPI application
app = FastAPI(
    title=settings.PROJECT_NAME,
    description="API for predicting used car prices using machine learning models with comprehensive validation and error handling",
    version=settings.VERSION,
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
    debug=settings.DEBUG
)

# Setup error handlers first
setup_error_handlers(app)

# Add request ID middleware
app.add_middleware(RequestIDMiddleware)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_HOSTS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
    expose_headers=["X-Request-ID", "X-Process-Time"]
)

# Add request timing middleware
@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    """Add processing time to response headers"""
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    return response

# Include API routes
app.include_router(api_router)

# Root endpoint
@app.get("/", response_model=Dict[str, Any])
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Used Car Price Prediction API",
        "version": settings.PROJECT_VERSION,
        "description": "ML-powered API for predicting used car prices with comprehensive validation",
        "features": [
            "Single and batch predictions",
            "Model management",
            "Health monitoring",
            "Comprehensive validation",
            "Error handling"
        ],
        "endpoints": {
            "docs": "/docs",
            "redoc": "/redoc",
            "health": "/api/v1/health",
            "predictions": "/api/v1/predictions",
            "model_management": "/api/v1/model",
            "examples": "/api/v1/predictions/examples"
        },
        "timestamp": datetime.utcnow().isoformat()
    }

@app.get("/favicon.ico")
async def favicon():
    """Favicon endpoint to prevent 404 errors"""
    return JSONResponse(content={"message": "No favicon available"}, status_code=204)

# Global exception handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Handle HTTP exceptions"""
    logger.warning(f"HTTP exception on {request.url}: {exc.status_code} - {exc.detail}")
    
    error_response = ErrorResponse(
        error="HTTPException",
        message=exc.detail,
        details={"status_code": exc.status_code},
        request_id=getattr(request.state, 'request_id', None),
        timestamp=time.time()
    )
    
    return JSONResponse(
        status_code=exc.status_code,
        content=error_response.dict()
    )

@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError):
    """Handle validation errors"""
    logger.warning(f"Validation error on {request.url}: {str(exc)}")
    
    error_response = ErrorResponse(
        error="ValidationError",
        message=str(exc),
        details={"type": "ValueError"},
        request_id=getattr(request.state, 'request_id', None),
        timestamp=time.time()
    )
    
    return JSONResponse(
        status_code=400,
        content=error_response.dict()
    )

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler for unhandled exceptions"""
    logger.error(f"Unhandled exception on {request.url}: {type(exc).__name__}: {str(exc)}")
    
    error_response = ErrorResponse(
        error="InternalServerError",
        message="An unexpected error occurred. Please try again later.",
        details={"type": type(exc).__name__} if settings.DEBUG else None,
        request_id=getattr(request.state, 'request_id', None),
        timestamp=time.time()
    )
    
    return JSONResponse(
        status_code=500,
        content=error_response.dict()
    )

if __name__ == "__main__":
    logger.info(f"Starting server on {settings.HOST}:{settings.PORT}")
    
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        log_level="info" if not settings.DEBUG else "debug",
        access_log=True
    )