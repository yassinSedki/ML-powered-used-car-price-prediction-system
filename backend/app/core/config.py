from pydantic_settings import BaseSettings
from typing import List, Optional
import os
from pathlib import Path

class Settings(BaseSettings):
    """Application settings and configuration"""
    
    # Project information
    PROJECT_NAME: str = "Used Car Price Prediction API"
    PROJECT_DESCRIPTION: str = "FastAPI backend for predicting used car prices using machine learning"
    VERSION: str = "1.0.0"
    
    # Server configuration
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    DEBUG: bool = False
    
    # CORS settings
    ALLOWED_HOSTS: List[str] = [
        "http://localhost:3000",  # React development server
        "http://localhost:8000",  # FastAPI server
        "http://127.0.0.1:3000",
        "http://127.0.0.1:8000",
    ]
    
    # Model configuration
    MODEL_PATH: str = "../models"
    MODEL_FILENAME: str = "best_model.pkl"
    PREPROCESSORS_FILENAME: str = "preprocessors.joblib"
    FEATURE_INFO_FILENAME: str = "feature_info.json"
    MODEL_METADATA_FILENAME: str = "model_metadata.json"
    
    # API configuration
    API_V1_PREFIX: str = "/api/v1"
    MAX_PREDICTION_BATCH_SIZE: int = 100
    REQUEST_TIMEOUT: int = 30
    
    # Logging configuration
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    LOG_FILE: Optional[str] = None  # Set to enable file logging
    
    # Security settings
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Rate limiting
    RATE_LIMIT_REQUESTS: int = 100
    RATE_LIMIT_WINDOW: int = 60  # seconds
    
    # Cache settings
    ENABLE_CACHE: bool = True
    CACHE_TTL: int = 300  # 5 minutes
    
    # Monitoring and health check
    HEALTH_CHECK_INTERVAL: int = 60  # seconds
    
    # Environment-specific settings
    ENVIRONMENT: str = "development"  # development, staging, production
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True
    
    def get_model_path(self) -> Path:
        """Get the absolute path to the models directory"""
        current_dir = Path(__file__).parent.parent.parent
        return current_dir / self.MODEL_PATH
    
    def get_full_model_path(self, filename: str) -> Path:
        """Get the full path to a specific model file"""
        return self.get_model_path() / filename
    
    @property
    def is_development(self) -> bool:
        """Check if running in development mode"""
        return self.ENVIRONMENT.lower() == "development"
    
    @property
    def is_production(self) -> bool:
        """Check if running in production mode"""
        return self.ENVIRONMENT.lower() == "production"

# Create global settings instance
settings = Settings()

def get_settings() -> Settings:
    """Get the global settings instance"""
    return settings

# Development-specific overrides
if settings.is_development:
    settings.DEBUG = True
    settings.LOG_LEVEL = "DEBUG"
    settings.ALLOWED_HOSTS.extend([
        "*"  # Allow all origins in development (use with caution)
    ])

# Production-specific overrides
if settings.is_production:
    settings.DEBUG = False
    settings.LOG_LEVEL = "WARNING"
    # Remove wildcard from allowed hosts in production
    if "*" in settings.ALLOWED_HOSTS:
        settings.ALLOWED_HOSTS.remove("*")