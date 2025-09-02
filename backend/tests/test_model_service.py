import pytest
import numpy as np
import pandas as pd
from unittest.mock import Mock, patch, MagicMock
from pathlib import Path
import tempfile
import os

from app.services.model_service import ModelService
from app.services.model_manager import ModelManager
from app.models.schemas import CarPredictionRequest

class TestModelService:
    """Test the ModelService class."""
    
    @pytest.fixture
    def mock_model_manager(self):
        """Create a mock model manager."""
        manager = Mock(spec=ModelManager)
        manager.list_versions.return_value = ["v1.0.0", "v1.1.0"]
        manager.get_storage_info.return_value = {
            "total_versions": 2,
            "total_size_mb": 30.5,
            "available_space_mb": 1000.0
        }
        return manager
    
    @pytest.fixture
    def model_service(self, mock_model_manager):
        """Create a ModelService instance with mocked dependencies."""
        return ModelService(model_manager_instance=mock_model_manager)
    
    def test_initialization(self, model_service):
        """Test ModelService initialization."""
        assert model_service.model is None
        assert model_service.preprocessor is None
        assert model_service.feature_columns is None
        assert model_service.model_metadata is None
        assert model_service.label_encoders is None
        assert model_service.scaler is None
        assert model_service.is_loaded is False
        assert model_service.load_timestamp is None
        assert model_service.current_version is None
    
    @patch('app.services.model_service.joblib.load')
    @patch('app.services.model_service.Path.exists')
    def test_load_model_success(self, mock_exists, mock_joblib_load, model_service):
        """Test successful model loading."""
        # Mock file existence
        mock_exists.return_value = True
        
        # Mock loaded components
        mock_model = Mock()
        mock_preprocessor = Mock()
        mock_scaler = Mock()
        
        mock_joblib_load.side_effect = [
            mock_model,
            mock_preprocessor,
            mock_scaler
        ]
        
        # Mock JSON files
        with patch('builtins.open', create=True) as mock_open:
            mock_open.return_value.__enter__.return_value.read.side_effect = [
                '{"features": ["brand", "model", "year"]}',  # feature_info.json
                '{"model_type": "RandomForest", "version": "v1.0.0"}',  # model_metadata.json
                '{"brand": {"Toyota": 0, "Honda": 1}}'  # label_encoders.json
            ]
            
            # Test loading
            result = model_service.load_model()
            
            assert result is True
            assert model_service.is_loaded is True
            assert model_service.model is mock_model
            assert model_service.preprocessor is mock_preprocessor
            assert model_service.scaler is mock_scaler
            assert model_service.load_timestamp is not None
    
    @patch('app.services.model_service.Path.exists')
    def test_load_model_file_not_found(self, mock_exists, model_service):
        """Test model loading when files don't exist."""
        mock_exists.return_value = False
        
        result = model_service.load_model()
        
        assert result is False
        assert model_service.is_loaded is False
    
    def test_extract_engine_features(self, model_service):
        """Test engine feature extraction."""
        # Test various engine strings
        test_cases = [
            ("2.5L 4-Cylinder", (2.5, 4)),
            ("3.0L V6", (3.0, 6)),
            ("1.8L Turbo", (1.8, 4)),  # Default to 4 if not specified
            ("Electric", (0.0, 0)),
            ("Unknown", (2.0, 4))  # Default values
        ]
        
        for engine_str, expected in test_cases:
            displacement, cylinders = model_service._extract_engine_features(engine_str)
            assert displacement == expected[0]
            assert cylinders == expected[1]
    
    def test_create_derived_features(self, model_service):
        """Test derived feature creation."""
        # Sample data
        data = pd.DataFrame({
            'year': [2020, 2015, 2018],
            'brand': ['Toyota', 'BMW', 'Honda'],
            'mileage': [25000, 80000, 45000],
            'engine_displacement': [2.5, 3.0, 1.8],
            'engine_cylinders': [4, 6, 4]
        })
        
        result = model_service._create_derived_features(data)
        
        # Check that derived features are created
        assert 'car_age' in result.columns
        assert 'is_luxury_brand' in result.columns
        assert 'mileage_per_year' in result.columns
        assert 'is_high_mileage' in result.columns
        assert 'power_per_liter' in result.columns
        
        # Check some values
        current_year = pd.Timestamp.now().year
        expected_ages = current_year - data['year']
        pd.testing.assert_series_equal(result['car_age'], expected_ages, check_names=False)
        
        # Check luxury brand detection
        assert result.loc[1, 'is_luxury_brand'] == 1  # BMW
        assert result.loc[0, 'is_luxury_brand'] == 0  # Toyota
    
    @patch.object(ModelService, '_extract_engine_features')
    @patch.object(ModelService, '_create_derived_features')
    def test_preprocess_input(self, mock_derived_features, mock_engine_features, model_service):
        """Test input preprocessing."""
        # Setup mocks
        model_service.label_encoders = {
            'brand': {'Toyota': 0, 'Honda': 1},
            'fuel_type': {'Gasoline': 0, 'Hybrid': 1}
        }
        model_service.feature_columns = ['brand', 'year', 'mileage', 'fuel_type']
        model_service.scaler = Mock()
        model_service.scaler.transform.return_value = np.array([[0.5, 0.3, 0.8, 0.2]])
        
        mock_engine_features.return_value = (2.5, 4)
        mock_derived_features.return_value = pd.DataFrame({
            'brand': [0],
            'year': [2020],
            'mileage': [25000],
            'fuel_type': [0]
        })
        
        # Test data
        data = {
            'brand': 'Toyota',
            'year': 2020,
            'mileage': 25000,
            'fuel_type': 'Gasoline',
            'engine': '2.5L 4-Cylinder'
        }
        
        result = model_service._preprocess_input(data)
        
        assert result is not None
        assert result.shape == (1, 4)
        mock_engine_features.assert_called_once_with('2.5L 4-Cylinder')
        mock_derived_features.assert_called_once()
        model_service.scaler.transform.assert_called_once()
    
    def test_preprocess_input_unseen_category(self, model_service):
        """Test preprocessing with unseen categorical values."""
        model_service.label_encoders = {
            'brand': {'Toyota': 0, 'Honda': 1}
        }
        model_service.feature_columns = ['brand', 'year']
        model_service.scaler = Mock()
        model_service.scaler.transform.return_value = np.array([[0.5, 0.3]])
        
        with patch.object(model_service, '_extract_engine_features', return_value=(2.0, 4)):
            with patch.object(model_service, '_create_derived_features') as mock_derived:
                mock_derived.return_value = pd.DataFrame({
                    'brand': [0],  # Should be mapped to most frequent (Toyota=0)
                    'year': [2020]
                })
                
                # Test with unseen brand
                data = {
                    'brand': 'UnknownBrand',
                    'year': 2020,
                    'engine': '2.0L 4-Cylinder'
                }
                
                result = model_service._preprocess_input(data)
                assert result is not None
    
    @patch.object(ModelService, '_preprocess_input')
    def test_predict_success(self, mock_preprocess, model_service):
        """Test successful prediction."""
        # Setup
        model_service.is_loaded = True
        model_service.model = Mock()
        model_service.model.predict.return_value = np.array([25000.0])
        model_service.current_version = "v1.0.0"
        
        mock_preprocess.return_value = np.array([[0.5, 0.3, 0.8, 0.2]])
        
        # Test data
        car_data = CarPredictionRequest(
            brand="Toyota",
            model="Camry",
            year=2020,
            mileage=25000,
            fuel_type="Gasoline",
            transmission="Automatic",
            engine="2.5L 4-Cylinder",
            ext_col="White",
            int_col="Black",
            accident="None reported",
            clean_title="Yes"
        )
        
        result = model_service.predict(car_data)
        
        assert result is not None
        assert "predicted_price" in result
        assert "confidence_score" in result
        assert "price_range" in result
        assert "model_version" in result
        assert "prediction_id" in result
        assert result["predicted_price"] == 25000.0
        assert result["model_version"] == "v1.0.0"
    
    def test_predict_model_not_loaded(self, model_service):
        """Test prediction when model is not loaded."""
        model_service.is_loaded = False
        
        car_data = CarPredictionRequest(
            brand="Toyota",
            model="Camry",
            year=2020,
            mileage=25000,
            fuel_type="Gasoline",
            transmission="Automatic",
            engine="2.5L 4-Cylinder",
            ext_col="White",
            int_col="Black",
            accident="None reported",
            clean_title="Yes"
        )
        
        with pytest.raises(ValueError, match="Model not loaded"):
            model_service.predict(car_data)
    
    @patch.object(ModelService, 'predict')
    def test_predict_batch(self, mock_predict, model_service):
        """Test batch prediction."""
        # Setup mock
        mock_predict.side_effect = [
            {
                "predicted_price": 25000.0,
                "confidence_score": 0.85,
                "price_range": {"min": 23000.0, "max": 27000.0},
                "model_version": "v1.0.0",
                "prediction_id": "test-1"
            },
            {
                "predicted_price": 22000.0,
                "confidence_score": 0.82,
                "price_range": {"min": 20000.0, "max": 24000.0},
                "model_version": "v1.0.0",
                "prediction_id": "test-2"
            }
        ]
        
        # Test data
        cars_data = [
            CarPredictionRequest(
                brand="Toyota",
                model="Camry",
                year=2020,
                mileage=25000,
                fuel_type="Gasoline",
                transmission="Automatic",
                engine="2.5L 4-Cylinder",
                ext_col="White",
                int_col="Black",
                accident="None reported",
                clean_title="Yes"
            ),
            CarPredictionRequest(
                brand="Honda",
                model="Civic",
                year=2019,
                mileage=30000,
                fuel_type="Gasoline",
                transmission="Manual",
                engine="1.8L 4-Cylinder",
                ext_col="Blue",
                int_col="Gray",
                accident="None reported",
                clean_title="Yes"
            )
        ]
        
        result = model_service.predict_batch(cars_data)
        
        assert result is not None
        assert "predictions" in result
        assert "batch_id" in result
        assert "total_predictions" in result
        assert "processing_time_ms" in result
        assert len(result["predictions"]) == 2
        assert result["total_predictions"] == 2
    
    async def test_get_model_info(self, model_service, mock_model_manager):
        """Test getting model information."""
        # Setup
        model_service.is_loaded = True
        model_service.model_metadata = {
            "model_type": "RandomForestRegressor",
            "version": "v1.0.0",
            "training_date": "2024-01-01T00:00:00Z"
        }
        model_service.feature_columns = ["brand", "model", "year"]
        model_service.current_version = "v1.0.0"
        
        result = await model_service.get_model_info()
        
        assert result is not None
        assert "model_type" in result
        assert "version" in result
        assert "features_count" in result
        assert "current_version" in result
        assert "available_versions" in result
        assert "storage_info" in result
        assert result["features_count"] == 3
    
    async def test_health_check_healthy(self, model_service):
        """Test health check when model is healthy."""
        model_service.is_loaded = True
        model_service.model = Mock()
        model_service.model.predict.return_value = np.array([25000.0])
        
        with patch.object(model_service, '_preprocess_input', return_value=np.array([[0.5, 0.3, 0.8, 0.2]])):
            result = await model_service.health_check()
            
            assert result["status"] == "healthy"
            assert "response_time_ms" in result
            assert "last_check" in result
    
    async def test_health_check_unhealthy(self, model_service):
        """Test health check when model is unhealthy."""
        model_service.is_loaded = False
        
        result = await model_service.health_check()
        
        assert result["status"] == "unhealthy"
        assert "Model not loaded" in result["message"]
    
    async def test_cleanup(self, model_service):
        """Test cleanup method."""
        # Setup some state
        model_service.model = Mock()
        model_service.is_loaded = True
        model_service.current_version = "v1.0.0"
        
        await model_service.cleanup()
        
        assert model_service.model is None
        assert model_service.is_loaded is False
        assert model_service.current_version is None