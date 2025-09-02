import pytest
import json
from fastapi.testclient import TestClient
from httpx import AsyncClient
from unittest.mock import patch, MagicMock

class TestHealthEndpoints:
    """Test health check endpoints."""
    
    def test_health_check(self, client: TestClient):
        """Test the main health check endpoint."""
        response = client.get("/api/v1/health/")
        assert response.status_code == 200
        
        data = response.json()
        assert "status" in data
        assert "timestamp" in data
        assert "version" in data
        assert "uptime_seconds" in data
        assert "components" in data
    
    def test_readiness_check(self, client: TestClient):
        """Test the readiness check endpoint."""
        response = client.get("/api/v1/health/ready")
        # Response can be 200 or 503 depending on model state
        assert response.status_code in [200, 503]
        
        data = response.json()
        assert "ready" in data
        assert "message" in data
        assert "timestamp" in data
    
    def test_liveness_check(self, client: TestClient):
        """Test the liveness check endpoint."""
        response = client.get("/api/v1/health/live")
        assert response.status_code == 200
        
        data = response.json()
        assert data["alive"] is True
        assert "timestamp" in data
        assert "uptime_seconds" in data

class TestPredictionEndpoints:
    """Test prediction endpoints."""
    
    @patch('app.services.model_service.model_service.is_loaded', True)
    @patch('app.services.model_service.model_service.predict')
    def test_single_prediction_success(self, mock_predict, client: TestClient, sample_car_data):
        """Test successful single car prediction."""
        # Mock the prediction result
        mock_predict.return_value = {
            "predicted_price": 25000.0,
            "confidence_score": 0.85,
            "price_range": {"min": 23000.0, "max": 27000.0},
            "model_version": "v1.0.0",
            "prediction_id": "test-123"
        }
        
        response = client.post("/api/v1/predictions/predict", json=sample_car_data)
        assert response.status_code == 200
        
        data = response.json()
        assert "predicted_price" in data
        assert "confidence_score" in data
        assert "price_range" in data
        assert "model_version" in data
        assert "prediction_id" in data
    
    def test_single_prediction_invalid_data(self, client: TestClient):
        """Test single prediction with invalid data."""
        invalid_data = {
            "brand": "Toyota",
            # Missing required fields
        }
        
        response = client.post("/api/v1/predictions/predict", json=invalid_data)
        assert response.status_code == 422  # Validation error
    
    @patch('app.services.model_service.model_service.is_loaded', True)
    @patch('app.services.model_service.model_service.predict_batch')
    def test_batch_prediction_success(self, mock_predict_batch, client: TestClient, sample_batch_data):
        """Test successful batch prediction."""
        # Mock the batch prediction result
        mock_predict_batch.return_value = {
            "predictions": [
                {
                    "predicted_price": 25000.0,
                    "confidence_score": 0.85,
                    "price_range": {"min": 23000.0, "max": 27000.0},
                    "model_version": "v1.0.0",
                    "prediction_id": "test-123"
                },
                {
                    "predicted_price": 22000.0,
                    "confidence_score": 0.82,
                    "price_range": {"min": 20000.0, "max": 24000.0},
                    "model_version": "v1.0.0",
                    "prediction_id": "test-124"
                }
            ],
            "batch_id": "batch-123",
            "total_predictions": 2,
            "processing_time_ms": 150.5
        }
        
        response = client.post("/api/v1/predictions/predict/batch", json=sample_batch_data)
        assert response.status_code == 200
        
        data = response.json()
        assert "predictions" in data
        assert "batch_id" in data
        assert "total_predictions" in data
        assert "processing_time_ms" in data
        assert len(data["predictions"]) == 2
    
    def test_batch_prediction_empty_list(self, client: TestClient):
        """Test batch prediction with empty car list."""
        empty_batch = {"cars": []}
        
        response = client.post("/api/v1/predictions/predict/batch", json=empty_batch)
        assert response.status_code == 422  # Validation error
    
    @patch('app.services.model_service.model_service.is_loaded', False)
    def test_prediction_model_not_loaded(self, client: TestClient, sample_car_data):
        """Test prediction when model is not loaded."""
        response = client.post("/api/v1/predictions/predict", json=sample_car_data)
        assert response.status_code == 503  # Service unavailable
    
    @patch('app.services.model_service.model_service.is_loaded', True)
    def test_get_examples(self, client: TestClient):
        """Test getting example car data."""
        response = client.get("/api/v1/predictions/examples")
        assert response.status_code == 200
        
        data = response.json()
        assert "examples" in data
        assert isinstance(data["examples"], list)
    
    @patch('app.services.model_service.model_service.get_model_info')
    async def test_get_model_info(self, mock_get_info, client: TestClient):
        """Test getting model information."""
        # Mock model info
        mock_get_info.return_value = {
            "model_type": "RandomForestRegressor",
            "version": "v1.0.0",
            "features_count": 25,
            "training_date": "2024-01-01T00:00:00Z",
            "performance_metrics": {
                "r2_score": 0.85,
                "mae": 2500.0,
                "rmse": 3200.0
            }
        }
        
        response = client.get("/api/v1/predictions/model/info")
        assert response.status_code == 200
        
        data = response.json()
        assert "model_type" in data
        assert "version" in data
        assert "features_count" in data

class TestModelManagementEndpoints:
    """Test model management endpoints."""
    
    @patch('app.services.model_service.model_service.list_versions')
    def test_list_versions(self, mock_list_versions, client: TestClient):
        """Test listing model versions."""
        mock_list_versions.return_value = ["v1.0.0", "v1.1.0", "v2.0.0"]
        
        response = client.get("/api/v1/model/versions")
        assert response.status_code == 200
        
        data = response.json()
        assert "success" in data
        assert data["success"] is True
        assert "data" in data
        assert "versions" in data["data"]
    
    @patch('app.services.model_service.model_service.get_version_info')
    def test_get_version_info(self, mock_get_version_info, client: TestClient):
        """Test getting version information."""
        mock_get_version_info.return_value = {
            "version": "v1.0.0",
            "created_at": "2024-01-01T00:00:00Z",
            "size_mb": 15.2,
            "model_type": "RandomForestRegressor"
        }
        
        response = client.get("/api/v1/model/versions/v1.0.0")
        assert response.status_code == 200
        
        data = response.json()
        assert "success" in data
        assert data["success"] is True
        assert "data" in data
    
    @patch('app.services.model_service.model_service.switch_version')
    def test_switch_version_success(self, mock_switch_version, client: TestClient):
        """Test successful version switching."""
        mock_switch_version.return_value = True
        
        switch_request = {"version": "v1.1.0"}
        response = client.post("/api/v1/model/switch", json=switch_request)
        assert response.status_code == 200
        
        data = response.json()
        assert data["success"] is True
        assert "Successfully switched" in data["message"]
    
    @patch('app.services.model_service.model_service.switch_version')
    def test_switch_version_failure(self, mock_switch_version, client: TestClient):
        """Test failed version switching."""
        mock_switch_version.return_value = False
        
        switch_request = {"version": "invalid-version"}
        response = client.post("/api/v1/model/switch", json=switch_request)
        assert response.status_code == 400
    
    @patch('app.services.model_service.model_service.reload_model')
    async def test_reload_model_success(self, mock_reload_model, client: TestClient):
        """Test successful model reload."""
        mock_reload_model.return_value = True
        
        response = client.post("/api/v1/model/reload")
        assert response.status_code == 200
        
        data = response.json()
        assert data["success"] is True
        assert "reloaded successfully" in data["message"]
    
    @patch('app.services.model_service.model_service.backup_current_version')
    def test_backup_current_version(self, mock_backup, client: TestClient):
        """Test backing up current version."""
        mock_backup.return_value = True
        
        response = client.post("/api/v1/model/backup")
        assert response.status_code == 200
        
        data = response.json()
        assert data["success"] is True
        assert "Backup created" in data["message"]
    
    @patch('app.services.model_service.model_service.cleanup_old_versions')
    def test_cleanup_old_versions(self, mock_cleanup, client: TestClient):
        """Test cleaning up old versions."""
        mock_cleanup.return_value = 3  # 3 versions deleted
        
        cleanup_request = {"keep_count": 5}
        response = client.post("/api/v1/model/cleanup", json=cleanup_request)
        assert response.status_code == 200
        
        data = response.json()
        assert data["success"] is True
        assert "Cleaned up 3 old versions" in data["message"]
    
    def test_get_storage_info(self, client: TestClient):
        """Test getting storage information."""
        response = client.get("/api/v1/model/storage")
        assert response.status_code == 200
        
        data = response.json()
        assert "success" in data
        assert "data" in data

class TestErrorHandling:
    """Test error handling scenarios."""
    
    def test_invalid_endpoint(self, client: TestClient):
        """Test accessing invalid endpoint."""
        response = client.get("/api/v1/invalid-endpoint")
        assert response.status_code == 404
    
    def test_invalid_method(self, client: TestClient):
        """Test using invalid HTTP method."""
        response = client.delete("/api/v1/health/")
        assert response.status_code == 405  # Method not allowed
    
    def test_malformed_json(self, client: TestClient):
        """Test sending malformed JSON."""
        response = client.post(
            "/api/v1/predictions/predict",
            data="{invalid json}",
            headers={"Content-Type": "application/json"}
        )
        assert response.status_code == 422