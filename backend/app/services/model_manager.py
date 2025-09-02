import os
import shutil
import joblib
import json
import hashlib
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime
from pathlib import Path
import logging
from dataclasses import dataclass, asdict
from sklearn.base import BaseEstimator
from sklearn.preprocessing import StandardScaler, LabelEncoder

from ..core.config import get_settings
from ..core.logging import get_logger

settings = get_settings()

@dataclass
class ModelVersion:
    """Model version information"""
    version: str
    created_at: datetime
    model_type: str
    performance_metrics: Dict[str, float]
    file_hash: str
    description: str = ""
    is_active: bool = False
    file_size_mb: float = 0.0
    
    def to_dict(self) -> Dict[str, Any]:
        data = asdict(self)
        data['created_at'] = self.created_at.isoformat()
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ModelVersion':
        data['created_at'] = datetime.fromisoformat(data['created_at'])
        return cls(**data)

class ModelManager:
    """Enhanced model management with versioning and persistence"""
    
    def __init__(self):
        self.logger = get_logger(__name__)
        self.models_dir = Path(settings.MODEL_PATH)
        self.versions_file = self.models_dir / "versions.json"
        self.backup_dir = self.models_dir / "backups"
        self.active_version: Optional[str] = None
        self.versions: Dict[str, ModelVersion] = {}
        
        # Ensure directories exist
        self.models_dir.mkdir(parents=True, exist_ok=True)
        self.backup_dir.mkdir(parents=True, exist_ok=True)
        
        # Load existing versions
        self._load_versions()
    
    def _load_versions(self) -> None:
        """Load version information from disk"""
        try:
            if self.versions_file.exists():
                with open(self.versions_file, 'r') as f:
                    data = json.load(f)
                    self.versions = {
                        version: ModelVersion.from_dict(info)
                        for version, info in data.get('versions', {}).items()
                    }
                    self.active_version = data.get('active_version')
                self.logger.info(f"Loaded {len(self.versions)} model versions")
            else:
                self.logger.info("No existing versions file found")
        except Exception as e:
            self.logger.error(f"Failed to load versions: {e}")
            self.versions = {}
            self.active_version = None
    
    def _save_versions(self) -> None:
        """Save version information to disk"""
        try:
            data = {
                'active_version': self.active_version,
                'versions': {
                    version: info.to_dict()
                    for version, info in self.versions.items()
                }
            }
            with open(self.versions_file, 'w') as f:
                json.dump(data, f, indent=2)
            self.logger.info("Versions saved successfully")
        except Exception as e:
            self.logger.error(f"Failed to save versions: {e}")
    
    def _calculate_file_hash(self, file_path: Path) -> str:
        """Calculate SHA256 hash of a file"""
        hash_sha256 = hashlib.sha256()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_sha256.update(chunk)
        return hash_sha256.hexdigest()
    
    def _get_file_size_mb(self, file_path: Path) -> float:
        """Get file size in MB"""
        return file_path.stat().st_size / (1024 * 1024)
    
    def _get_version_dir(self, version: str) -> Path:
        """Get directory path for a specific version"""
        return self.models_dir / f"v{version}"
    
    def save_model(
        self,
        model: BaseEstimator,
        version: str,
        performance_metrics: Dict[str, float],
        preprocessors: Optional[Dict[str, Any]] = None,
        feature_columns: Optional[List[str]] = None,
        metadata: Optional[Dict[str, Any]] = None,
        description: str = "",
        set_as_active: bool = True
    ) -> bool:
        """Save a model with version control"""
        try:
            self.logger.info(f"Saving model version {version}...")
            
            # Create version directory
            version_dir = self._get_version_dir(version)
            version_dir.mkdir(parents=True, exist_ok=True)
            
            # Save main model
            model_file = version_dir / settings.MODEL_FILENAME
            joblib.dump(model, model_file)
            
            # Calculate file hash and size
            file_hash = self._calculate_file_hash(model_file)
            file_size = self._get_file_size_mb(model_file)
            
            # Save preprocessors if provided
            if preprocessors:
                for name, preprocessor in preprocessors.items():
                    preprocessor_file = version_dir / f"{name}.joblib"
                    joblib.dump(preprocessor, preprocessor_file)
            
            # Save feature columns
            if feature_columns:
                features_file = version_dir / "feature_columns.json"
                with open(features_file, 'w') as f:
                    json.dump(feature_columns, f, indent=2)
            
            # Save metadata
            model_metadata = {
                'version': version,
                'created_at': datetime.utcnow().isoformat(),
                'model_type': type(model).__name__,
                'performance_metrics': performance_metrics,
                'description': description,
                'file_hash': file_hash,
                'file_size_mb': file_size
            }
            
            if metadata:
                model_metadata.update(metadata)
            
            metadata_file = version_dir / "model_metadata.json"
            with open(metadata_file, 'w') as f:
                json.dump(model_metadata, f, indent=2)
            
            # Create version info
            version_info = ModelVersion(
                version=version,
                created_at=datetime.utcnow(),
                model_type=type(model).__name__,
                performance_metrics=performance_metrics,
                file_hash=file_hash,
                description=description,
                is_active=set_as_active,
                file_size_mb=file_size
            )
            
            # Update versions registry
            if set_as_active:
                # Mark all other versions as inactive
                for v in self.versions.values():
                    v.is_active = False
                self.active_version = version
                version_info.is_active = True
            
            self.versions[version] = version_info
            self._save_versions()
            
            # Create symlink to active version for easy access
            if set_as_active:
                self._create_active_symlink(version)
            
            self.logger.info(f"Model version {version} saved successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to save model version {version}: {e}")
            return False
    
    def _create_active_symlink(self, version: str) -> None:
        """Create symlink to active version"""
        try:
            active_link = self.models_dir / "active"
            version_dir = self._get_version_dir(version)
            
            # Remove existing symlink if it exists
            if active_link.exists() or active_link.is_symlink():
                active_link.unlink()
            
            # Create new symlink
            active_link.symlink_to(version_dir, target_is_directory=True)
            self.logger.info(f"Active symlink created for version {version}")
            
        except Exception as e:
            self.logger.warning(f"Failed to create active symlink: {e}")
    
    def load_model(self, version: Optional[str] = None) -> Tuple[bool, Dict[str, Any]]:
        """Load a specific model version or the active one"""
        try:
            target_version = version or self.active_version
            
            if not target_version:
                return False, {'error': 'No version specified and no active version set'}
            
            if target_version not in self.versions:
                return False, {'error': f'Version {target_version} not found'}
            
            version_dir = self._get_version_dir(target_version)
            if not version_dir.exists():
                return False, {'error': f'Version directory not found: {version_dir}'}
            
            # Load model files
            model_file = version_dir / settings.MODEL_FILENAME
            if not model_file.exists():
                return False, {'error': f'Model file not found: {model_file}'}
            
            model_data = {
                'model': joblib.load(model_file),
                'version': target_version,
                'version_info': self.versions[target_version]
            }
            
            # Load optional components
            optional_files = {
                'preprocessor': 'preprocessor.joblib',
                'label_encoders': 'label_encoders.joblib',
                'scaler': 'scaler.joblib'
            }
            
            for key, filename in optional_files.items():
                file_path = version_dir / filename
                if file_path.exists():
                    model_data[key] = joblib.load(file_path)
            
            # Load feature columns
            features_file = version_dir / "feature_columns.json"
            if features_file.exists():
                with open(features_file, 'r') as f:
                    model_data['feature_columns'] = json.load(f)
            
            # Load metadata
            metadata_file = version_dir / "model_metadata.json"
            if metadata_file.exists():
                with open(metadata_file, 'r') as f:
                    model_data['metadata'] = json.load(f)
            
            self.logger.info(f"Model version {target_version} loaded successfully")
            return True, model_data
            
        except Exception as e:
            self.logger.error(f"Failed to load model version {target_version}: {e}")
            return False, {'error': str(e)}
    
    def set_active_version(self, version: str) -> bool:
        """Set a version as the active one"""
        try:
            if version not in self.versions:
                self.logger.error(f"Version {version} not found")
                return False
            
            # Mark all versions as inactive
            for v in self.versions.values():
                v.is_active = False
            
            # Set new active version
            self.versions[version].is_active = True
            self.active_version = version
            
            # Update symlink
            self._create_active_symlink(version)
            
            # Save changes
            self._save_versions()
            
            self.logger.info(f"Version {version} set as active")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to set active version {version}: {e}")
            return False
    
    def delete_version(self, version: str, force: bool = False) -> bool:
        """Delete a model version"""
        try:
            if version not in self.versions:
                self.logger.error(f"Version {version} not found")
                return False
            
            if self.versions[version].is_active and not force:
                self.logger.error(f"Cannot delete active version {version} without force=True")
                return False
            
            # Create backup before deletion
            self.backup_version(version)
            
            # Remove version directory
            version_dir = self._get_version_dir(version)
            if version_dir.exists():
                shutil.rmtree(version_dir)
            
            # Remove from registry
            del self.versions[version]
            
            # Update active version if needed
            if self.active_version == version:
                self.active_version = None
                # Set most recent version as active if available
                if self.versions:
                    latest_version = max(
                        self.versions.keys(),
                        key=lambda v: self.versions[v].created_at
                    )
                    self.set_active_version(latest_version)
            
            self._save_versions()
            
            self.logger.info(f"Version {version} deleted successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to delete version {version}: {e}")
            return False
    
    def backup_version(self, version: str) -> bool:
        """Create a backup of a model version"""
        try:
            if version not in self.versions:
                self.logger.error(f"Version {version} not found")
                return False
            
            version_dir = self._get_version_dir(version)
            if not version_dir.exists():
                self.logger.error(f"Version directory not found: {version_dir}")
                return False
            
            # Create backup with timestamp
            timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
            backup_name = f"v{version}_{timestamp}"
            backup_path = self.backup_dir / backup_name
            
            # Copy version directory to backup
            shutil.copytree(version_dir, backup_path)
            
            self.logger.info(f"Version {version} backed up to {backup_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to backup version {version}: {e}")
            return False
    
    def list_versions(self) -> List[Dict[str, Any]]:
        """List all available model versions"""
        return [
            {
                'version': version,
                'is_active': info.is_active,
                'created_at': info.created_at.isoformat(),
                'model_type': info.model_type,
                'performance_metrics': info.performance_metrics,
                'description': info.description,
                'file_size_mb': info.file_size_mb
            }
            for version, info in sorted(
                self.versions.items(),
                key=lambda x: x[1].created_at,
                reverse=True
            )
        ]
    
    def get_version_info(self, version: str) -> Optional[Dict[str, Any]]:
        """Get detailed information about a specific version"""
        if version not in self.versions:
            return None
        
        info = self.versions[version]
        version_dir = self._get_version_dir(version)
        
        return {
            'version': version,
            'is_active': info.is_active,
            'created_at': info.created_at.isoformat(),
            'model_type': info.model_type,
            'performance_metrics': info.performance_metrics,
            'description': info.description,
            'file_hash': info.file_hash,
            'file_size_mb': info.file_size_mb,
            'directory_exists': version_dir.exists(),
            'files': list(version_dir.glob('*')) if version_dir.exists() else []
        }
    
    def cleanup_old_versions(self, keep_count: int = 5) -> int:
        """Clean up old versions, keeping only the specified number"""
        try:
            if len(self.versions) <= keep_count:
                return 0
            
            # Sort versions by creation date (oldest first)
            sorted_versions = sorted(
                self.versions.items(),
                key=lambda x: x[1].created_at
            )
            
            # Keep the most recent versions and the active version
            to_delete = []
            for version, info in sorted_versions[:-keep_count]:
                if not info.is_active:  # Never delete active version
                    to_delete.append(version)
            
            deleted_count = 0
            for version in to_delete:
                if self.delete_version(version, force=False):
                    deleted_count += 1
            
            self.logger.info(f"Cleaned up {deleted_count} old versions")
            return deleted_count
            
        except Exception as e:
            self.logger.error(f"Failed to cleanup old versions: {e}")
            return 0
    
    def get_storage_info(self) -> Dict[str, Any]:
        """Get storage information for all versions"""
        total_size = 0
        version_sizes = {}
        
        for version, info in self.versions.items():
            version_dir = self._get_version_dir(version)
            if version_dir.exists():
                size = sum(f.stat().st_size for f in version_dir.rglob('*') if f.is_file())
                size_mb = size / (1024 * 1024)
                version_sizes[version] = size_mb
                total_size += size_mb
        
        backup_size = 0
        if self.backup_dir.exists():
            backup_size = sum(f.stat().st_size for f in self.backup_dir.rglob('*') if f.is_file())
            backup_size = backup_size / (1024 * 1024)
        
        return {
            'total_size_mb': total_size,
            'backup_size_mb': backup_size,
            'version_count': len(self.versions),
            'active_version': self.active_version,
            'version_sizes': version_sizes
        }

# Global model manager instance
model_manager = ModelManager()