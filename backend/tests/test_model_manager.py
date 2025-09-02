import pytest
import tempfile
import shutil
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime
import json
import joblib

from app.services.model_manager import ModelManager, ModelVersion

class TestModelVersion:
    """Test the ModelVersion dataclass."""
    
    def test_model_version_creation(self):
        """Test creating a ModelVersion instance."""
        version = ModelVersion(
            version="v1.0.0",
            created_at=datetime.now(),
            model_path=Path("/test/model.joblib"),
            metadata_path=Path("/test/metadata.json"),
            size_bytes=1024000
        )
        
        assert version.version == "v1.0.0"
        assert isinstance(version.created_at, datetime)
        assert isinstance(version.model_path, Path)
        assert isinstance(version.metadata_path, Path)
        assert version.size_bytes == 1024000
    
    def test_model_version_size_mb_property(self):
        """Test the size_mb property calculation."""
        version = ModelVersion(
            version="v1.0.0",
            created_at=datetime.now(),
            model_path=Path("/test/model.joblib"),
            metadata_path=Path("/test/metadata.json"),
            size_bytes=2048000  # 2MB
        )
        
        assert version.size_mb == 2.0

class TestModelManager:
    """Test the ModelManager class."""
    
    @pytest.fixture
    def temp_dir(self):
        """Create a temporary directory for testing."""
        temp_dir = tempfile.mkdtemp()
        yield Path(temp_dir)
        shutil.rmtree(temp_dir)
    
    @pytest.fixture
    def model_manager(self, temp_dir):
        """Create a ModelManager instance with temporary directory."""
        return ModelManager(base_path=str(temp_dir))
    
    def test_initialization(self, model_manager, temp_dir):
        """Test ModelManager initialization."""
        assert model_manager.base_path == temp_dir
        assert model_manager.versions_path == temp_dir / "versions"
        assert model_manager.backups_path == temp_dir / "backups"
        
        # Check that directories are created
        assert model_manager.versions_path.exists()
        assert model_manager.backups_path.exists()
    
    def test_generate_version_id(self, model_manager):
        """Test version ID generation."""
        version_id = model_manager._generate_version_id()
        
        assert isinstance(version_id, str)
        assert len(version_id) > 0
        # Should be in format: v{timestamp}_{hash}
        assert version_id.startswith("v")
        assert "_" in version_id
    
    def test_save_model_version(self, model_manager, temp_dir):
        """Test saving a model version."""
        # Create mock model components
        mock_model = Mock()
        mock_preprocessor = Mock()
        mock_scaler = Mock()
        
        metadata = {
            "model_type": "RandomForestRegressor",
            "training_date": "2024-01-01T00:00:00Z",
            "performance_metrics": {
                "r2_score": 0.85,
                "mae": 2500.0
            }
        }
        
        feature_columns = ["brand", "model", "year", "mileage"]
        label_encoders = {"brand": {"Toyota": 0, "Honda": 1}}
        
        # Mock joblib.dump to avoid actual file operations
        with patch('app.services.model_manager.joblib.dump') as mock_dump:
            with patch('builtins.open', create=True) as mock_open:
                mock_file = Mock()
                mock_open.return_value.__enter__.return_value = mock_file
                
                version_id = model_manager.save_model_version(
                    model=mock_model,
                    preprocessor=mock_preprocessor,
                    scaler=mock_scaler,
                    metadata=metadata,
                    feature_columns=feature_columns,
                    label_encoders=label_encoders
                )
                
                assert version_id is not None
                assert version_id.startswith("v")
                
                # Check that joblib.dump was called for model components
                assert mock_dump.call_count == 3  # model, preprocessor, scaler
                
                # Check that JSON files were written
                assert mock_open.call_count >= 3  # metadata, features, encoders
    
    def test_load_model_version_success(self, model_manager, temp_dir):
        """Test successful model version loading."""
        version_id = "v20240101_123456_abcdef"
        
        # Create version directory structure
        version_dir = model_manager.versions_path / version_id
        version_dir.mkdir(parents=True)
        
        # Create mock files
        (version_dir / "model.joblib").touch()
        (version_dir / "preprocessor.joblib").touch()
        (version_dir / "scaler.joblib").touch()
        (version_dir / "metadata.json").write_text('{"model_type": "RandomForest"}')
        (version_dir / "feature_columns.json").write_text('["brand", "year"]')
        (version_dir / "label_encoders.json").write_text('{"brand": {"Toyota": 0}}')
        
        # Mock joblib.load
        with patch('app.services.model_manager.joblib.load') as mock_load:
            mock_load.side_effect = [Mock(), Mock(), Mock()]  # model, preprocessor, scaler
            
            result = model_manager.load_model_version(version_id)
            
            assert result is not None
            assert "model" in result
            assert "preprocessor" in result
            assert "scaler" in result
            assert "metadata" in result
            assert "feature_columns" in result
            assert "label_encoders" in result
            
            # Check that joblib.load was called 3 times
            assert mock_load.call_count == 3
    
    def test_load_model_version_not_found(self, model_manager):
        """Test loading a non-existent model version."""
        result = model_manager.load_model_version("non_existent_version")
        assert result is None
    
    def test_set_active_version(self, model_manager, temp_dir):
        """Test setting active version."""
        version_id = "v20240101_123456_abcdef"
        
        # Create version directory
        version_dir = model_manager.versions_path / version_id
        version_dir.mkdir(parents=True)
        
        success = model_manager.set_active_version(version_id)
        assert success is True
        
        # Check that active symlink was created
        active_link = model_manager.versions_path / "active"
        assert active_link.exists() or active_link.is_symlink()
    
    def test_set_active_version_not_found(self, model_manager):
        """Test setting active version for non-existent version."""
        success = model_manager.set_active_version("non_existent_version")
        assert success is False
    
    def test_get_active_version(self, model_manager, temp_dir):
        """Test getting active version."""
        version_id = "v20240101_123456_abcdef"
        
        # Create version directory and set as active
        version_dir = model_manager.versions_path / version_id
        version_dir.mkdir(parents=True)
        model_manager.set_active_version(version_id)
        
        active_version = model_manager.get_active_version()
        assert active_version == version_id
    
    def test_get_active_version_none(self, model_manager):
        """Test getting active version when none is set."""
        active_version = model_manager.get_active_version()
        assert active_version is None
    
    def test_list_versions(self, model_manager, temp_dir):
        """Test listing model versions."""
        # Create some version directories
        versions = ["v20240101_123456_abcdef", "v20240102_234567_fedcba", "v20240103_345678_ghijkl"]
        
        for version in versions:
            version_dir = model_manager.versions_path / version
            version_dir.mkdir(parents=True)
        
        # Create a non-version directory (should be ignored)
        (model_manager.versions_path / "not_a_version").mkdir()
        
        listed_versions = model_manager.list_versions()
        
        # Should return versions in reverse chronological order
        assert len(listed_versions) == 3
        assert all(v in versions for v in listed_versions)
        # Should be sorted (newest first)
        assert listed_versions == sorted(versions, reverse=True)
    
    def test_delete_version_success(self, model_manager, temp_dir):
        """Test successful version deletion."""
        version_id = "v20240101_123456_abcdef"
        
        # Create version directory with some files
        version_dir = model_manager.versions_path / version_id
        version_dir.mkdir(parents=True)
        (version_dir / "model.joblib").touch()
        (version_dir / "metadata.json").touch()
        
        success = model_manager.delete_version(version_id)
        assert success is True
        assert not version_dir.exists()
    
    def test_delete_version_not_found(self, model_manager):
        """Test deleting non-existent version."""
        success = model_manager.delete_version("non_existent_version")
        assert success is False
    
    def test_delete_active_version(self, model_manager, temp_dir):
        """Test deleting the currently active version."""
        version_id = "v20240101_123456_abcdef"
        
        # Create version and set as active
        version_dir = model_manager.versions_path / version_id
        version_dir.mkdir(parents=True)
        model_manager.set_active_version(version_id)
        
        success = model_manager.delete_version(version_id)
        assert success is False  # Should not delete active version
        assert version_dir.exists()
    
    def test_backup_version_success(self, model_manager, temp_dir):
        """Test successful version backup."""
        version_id = "v20240101_123456_abcdef"
        
        # Create version directory with files
        version_dir = model_manager.versions_path / version_id
        version_dir.mkdir(parents=True)
        (version_dir / "model.joblib").write_text("mock model data")
        (version_dir / "metadata.json").write_text('{"test": "data"}')
        
        success = model_manager.backup_version(version_id)
        assert success is True
        
        # Check that backup was created
        backup_files = list(model_manager.backups_path.glob(f"{version_id}_backup_*.tar.gz"))
        assert len(backup_files) == 1
    
    def test_backup_version_not_found(self, model_manager):
        """Test backing up non-existent version."""
        success = model_manager.backup_version("non_existent_version")
        assert success is False
    
    def test_get_version_info(self, model_manager, temp_dir):
        """Test getting version information."""
        version_id = "v20240101_123456_abcdef"
        
        # Create version directory with metadata
        version_dir = model_manager.versions_path / version_id
        version_dir.mkdir(parents=True)
        
        metadata = {
            "model_type": "RandomForestRegressor",
            "training_date": "2024-01-01T00:00:00Z",
            "performance_metrics": {"r2_score": 0.85}
        }
        
        (version_dir / "metadata.json").write_text(json.dumps(metadata))
        (version_dir / "model.joblib").write_text("x" * 1024)  # 1KB file
        
        version_info = model_manager.get_version_info(version_id)
        
        assert version_info is not None
        assert version_info.version == version_id
        assert version_info.size_bytes >= 1024
        assert isinstance(version_info.created_at, datetime)
    
    def test_get_version_info_not_found(self, model_manager):
        """Test getting info for non-existent version."""
        version_info = model_manager.get_version_info("non_existent_version")
        assert version_info is None
    
    def test_cleanup_old_versions(self, model_manager, temp_dir):
        """Test cleaning up old versions."""
        # Create multiple versions
        versions = []
        for i in range(10):
            version_id = f"v2024010{i}_123456_abcdef"
            version_dir = model_manager.versions_path / version_id
            version_dir.mkdir(parents=True)
            (version_dir / "model.joblib").touch()
            versions.append(version_id)
        
        # Set one as active (should not be deleted)
        model_manager.set_active_version(versions[5])
        
        # Keep only 5 versions
        deleted_count = model_manager.cleanup_old_versions(keep_count=5)
        
        # Should delete 5 versions (10 total - 5 to keep, but active is protected)
        assert deleted_count == 4  # 5 oldest + active protection
        
        remaining_versions = model_manager.list_versions()
        assert len(remaining_versions) <= 6  # 5 + active
    
    def test_get_storage_info(self, model_manager, temp_dir):
        """Test getting storage information."""
        # Create some versions
        for i in range(3):
            version_id = f"v2024010{i}_123456_abcdef"
            version_dir = model_manager.versions_path / version_id
            version_dir.mkdir(parents=True)
            (version_dir / "model.joblib").write_text("x" * 1024)  # 1KB each
        
        storage_info = model_manager.get_storage_info()
        
        assert "total_versions" in storage_info
        assert "total_size_mb" in storage_info
        assert "available_space_mb" in storage_info
        assert storage_info["total_versions"] == 3
        assert storage_info["total_size_mb"] > 0
    
    def test_cleanup_method(self, model_manager):
        """Test the cleanup method."""
        # This method should not raise any exceptions
        model_manager.cleanup()
        # No specific assertions needed as it's mainly for resource cleanup