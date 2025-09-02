import pytest
import asyncio
from typing import Generator, AsyncGenerator
from fastapi.testclient import TestClient
from httpx import AsyncClient
import os
import sys
from pathlib import Path

# Add the app directory to the Python path
sys.path.insert(0, str(Path(__file__).parent.parent / "app"))

from app.core.config import Settings
from app.services.model_service import ModelService
from app.services.model_manager import ModelManager

# Test settings
class TestSettings(Settings):
    """Test-specific settings"""
    ENVIRONMENT: str = "testing"
    DEBUG: bool = True
    LOG_LEVEL: str = "DEBUG"
    MODEL_PATH: str = "../models/test"
    
    class Config:
        env_file = ".env.test"
        env_file_encoding = "utf-8"
        case_sensitive = True

@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

@pytest.fixture(scope="session")
def test_settings() -> TestSettings:
    """Provide test settings."""
    return TestSettings()

@pytest.fixture(scope="session")
def test_model_manager() -> ModelManager:
    """Provide a test model manager."""
    return ModelManager(base_path="../models/test")

@pytest.fixture(scope="session")
def test_model_service(test_model_manager: ModelManager) -> ModelService:
    """Provide a test model service."""
    return ModelService(model_manager_instance=test_model_manager)

@pytest.fixture(scope="session")
def test_app():
    """Create a test FastAPI application."""
    # Import here to avoid circular imports
    from main import app
    return app

@pytest.fixture(scope="session")
def client(test_app) -> Generator[TestClient, None, None]:
    """Create a test client."""
    with TestClient(test_app) as test_client:
        yield test_client

@pytest.fixture(scope="session")
async def async_client(test_app) -> AsyncGenerator[AsyncClient, None]:
    """Create an async test client."""
    async with AsyncClient(app=test_app, base_url="http://test") as ac:
        yield ac

@pytest.fixture
def sample_car_data() -> dict:
    """Provide sample car data for testing."""
    return {
        "brand": "Toyota",
        "model": "Camry",
        "year": 2020,
        "mileage": 25000,
        "fuel_type": "Gasoline",
        "transmission": "Automatic",
        "engine": "2.5L 4-Cylinder",
        "ext_col": "White",
        "int_col": "Black",
        "accident": "None reported",
        "clean_title": "Yes"
    }

@pytest.fixture
def sample_batch_data(sample_car_data) -> dict:
    """Provide sample batch prediction data."""
    return {
        "cars": [sample_car_data, {
            **sample_car_data,
            "brand": "Honda",
            "model": "Civic",
            "year": 2019,
            "mileage": 30000
        }]
    }

@pytest.fixture(autouse=True)
def setup_test_environment(test_settings):
    """Setup test environment before each test."""
    # Set test environment variables
    os.environ["ENVIRONMENT"] = "testing"
    os.environ["DEBUG"] = "true"
    
    yield
    
    # Cleanup after test
    # Reset any global state if needed
    pass

# Pytest configuration
pytest_plugins = []