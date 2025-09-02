from fastapi import APIRouter, Depends, status, Query
from typing import Dict, List, Optional, Any
from pydantic import BaseModel, Field
from datetime import datetime

from ...services.model_service import model_service
from ...core.logging import get_logger
from ...core.auth import get_api_key  # Optional: for securing management endpoints
from ...core.exceptions import ServiceUnavailableError, ModelNotFoundError

router = APIRouter(prefix="/model", tags=["Model Management"])
logger = get_logger(__name__)

class ModelVersionInfo(BaseModel):
    """Model version information response"""
    version: str
    is_active: bool
    created_at: str
    model_type: str
    performance_metrics: Dict[str, float]
    description: str
    file_size_mb: float

class ModelSaveRequest(BaseModel):
    """Request to save a new model version"""
    version: str = Field(..., description="Version identifier")
    performance_metrics: Dict[str, float] = Field(..., description="Model performance metrics")
    description: str = Field("", description="Version description")
    set_as_active: bool = Field(True, description="Set as active version")

class ModelSwitchRequest(BaseModel):
    """Request to switch model version"""
    version: str = Field(..., description="Version to switch to")

class StorageInfo(BaseModel):
    """Storage information response"""
    total_size_mb: float
    backup_size_mb: float
    version_count: int
    active_version: Optional[str]
    version_sizes: Dict[str, float]

class CleanupRequest(BaseModel):
    """Request for cleanup operations"""
    keep_count: int = Field(5, ge=1, le=20, description="Number of versions to keep")

class ApiResponse(BaseModel):
    """Standard API response"""
    success: bool
    message: str
    data: Optional[Any] = None

# Logger is already defined above

@router.get("/versions", response_model=List[ModelVersionInfo])
async def list_model_versions():
    """List all available model versions"""
    try:
        versions = model_service.list_versions()
        return versions
    except Exception as e:
        logger.error(f"Failed to list model versions: {e}")
        raise ServiceUnavailableError(
            detail="Failed to retrieve model versions",
            service_name="model_service"
        )

@router.get("/versions/{version}", response_model=Dict[str, Any])
async def get_version_info(version: str):
    """Get detailed information about a specific model version"""
    try:
        version_info = model_service.get_version_info(version)
        if version_info is None:
            raise ModelNotFoundError(
                detail=f"Model version {version} not found",
                model_id=version
            )
        return version_info
    except ModelNotFoundError:
        raise
    except Exception as e:
        logger.error(f"Failed to get version info for {version}: {e}")
        raise ServiceUnavailableError(
            detail="Failed to retrieve version information",
            service_name="model_service"
        )

@router.get("/active", response_model=Dict[str, Any])
async def get_active_model_info():
    """Get information about the currently active model"""
    try:
        model_info = model_service.get_model_info()
        return model_info
    except Exception as e:
        logger.error(f"Failed to get active model info: {e}")
        raise ServiceUnavailableError(
            detail="Failed to retrieve active model information",
            service_name="model_service"
        )

@router.post("/switch", response_model=ApiResponse)
async def switch_model_version(request: ModelSwitchRequest):
    """Switch to a different model version"""
    try:
        success = model_service.switch_version(request.version)
        if not success:
            raise ModelNotFoundError(
                detail=f"Failed to switch to version {request.version}",
                model_id=request.version
            )
        
        return ApiResponse(
            success=True,
            message=f"Successfully switched to version {request.version}",
            data={"active_version": request.version}
        )
    except ModelNotFoundError:
        raise
    except Exception as e:
        logger.error(f"Failed to switch to version {request.version}: {e}")
        raise ServiceUnavailableError(
            detail="Failed to switch model version",
            service_name="model_service"
        )

@router.post("/reload", response_model=ApiResponse)
async def reload_model(version: Optional[str] = Query(None, description="Specific version to reload")):
    """Reload the current model or a specific version"""
    try:
        success = await model_service.reload_model(version)
        if not success:
            raise ServiceUnavailableError(
                detail="Failed to reload model",
                service_name="model_service"
            )
        
        return ApiResponse(
            success=True,
            message=f"Model {'version ' + version if version else ''} reloaded successfully",
            data={"reloaded_version": version or model_service.current_version}
        )
    except ServiceUnavailableError:
        raise
    except Exception as e:
        logger.error(f"Failed to reload model: {e}")
        raise ServiceUnavailableError(
            detail="Failed to reload model",
            service_name="model_service"
        )

@router.delete("/versions/{version}", response_model=ApiResponse)
async def delete_model_version(
    version: str,
    force: bool = Query(False, description="Force delete even if active")
):
    """Delete a specific model version"""
    try:
        success = model_service.delete_version(version, force)
        if not success:
            raise ModelNotFoundError(
                detail=f"Failed to delete version {version}. Use force=true to delete active version.",
                model_id=version
            )
        
        return ApiResponse(
            success=True,
            message=f"Version {version} deleted successfully"
        )
    except ModelNotFoundError:
        raise
    except Exception as e:
        logger.error(f"Failed to delete version {version}: {e}")
        raise ServiceUnavailableError(
            detail="Failed to delete model version",
            service_name="model_service"
        )

@router.post("/backup", response_model=ApiResponse)
async def backup_current_version():
    """Create a backup of the current active model version"""
    try:
        success = model_service.backup_current_version()
        if not success:
            raise ServiceUnavailableError(
                detail="Failed to create backup. No active version found.",
                service_name="model_service"
            )
        
        return ApiResponse(
            success=True,
            message=f"Backup created for version {model_service.current_version}"
        )
    except ServiceUnavailableError:
        raise
    except Exception as e:
        logger.error(f"Failed to create backup: {e}")
        raise ServiceUnavailableError(
            detail="Failed to create backup",
            service_name="model_service"
        )

@router.post("/backup/{version}", response_model=ApiResponse)
async def backup_specific_version(version: str):
    """Create a backup of a specific model version"""
    try:
        success = model_service.model_manager.backup_version(version)
        if not success:
            raise ModelNotFoundError(
                detail=f"Version {version} not found or backup failed",
                model_id=version
            )
        
        return ApiResponse(
            success=True,
            message=f"Backup created for version {version}"
        )
    except ModelNotFoundError:
        raise
    except Exception as e:
        logger.error(f"Failed to backup version {version}: {e}")
        raise ServiceUnavailableError(
            detail="Failed to create backup",
            service_name="model_service"
        )

@router.post("/cleanup", response_model=ApiResponse)
async def cleanup_old_versions(request: CleanupRequest):
    """Clean up old model versions, keeping only the specified number"""
    try:
        deleted_count = model_service.cleanup_old_versions(request.keep_count)
        
        return ApiResponse(
            success=True,
            message=f"Cleaned up {deleted_count} old versions",
            data={"deleted_count": deleted_count, "kept_count": request.keep_count}
        )
    except Exception as e:
        logger.error(f"Failed to cleanup old versions: {e}")
        raise ServiceUnavailableError(
            detail="Failed to cleanup old versions",
            service_name="model_service"
        )

@router.get("/storage", response_model=StorageInfo)
async def get_storage_info():
    """Get storage information for all model versions"""
    try:
        storage_info = model_service.model_manager.get_storage_info()
        return StorageInfo(**storage_info)
    except Exception as e:
        logger.error(f"Failed to get storage info: {e}")
        raise ServiceUnavailableError(
            detail="Failed to retrieve storage information",
            service_name="model_service"
        )

@router.get("/health", response_model=Dict[str, Any])
async def model_management_health():
    """Health check for model management system"""
    try:
        health_info = {
            "status": "healthy",
            "timestamp": datetime.utcnow().isoformat(),
            "model_loaded": model_service.is_loaded,
            "active_version": model_service.current_version,
            "total_versions": len(model_service.list_versions()),
            "storage_info": model_service.model_manager.get_storage_info()
        }
        
        # Test model service health
        model_health = await model_service.health_check()
        health_info["model_service_health"] = model_health
        
        return health_info
    except Exception as e:
        logger.error(f"Model management health check failed: {e}")
        raise ServiceUnavailableError(
            detail="Model management health check failed",
            service_name="model_service"
        )

# Optional: Protected endpoints for sensitive operations
# Uncomment and implement authentication as needed

# @router.post("/save", response_model=ApiResponse, dependencies=[Depends(get_api_key)])
# async def save_model_version(request: ModelSaveRequest):
#     """Save a new model version (Protected endpoint)"""
#     try:
#         # This would typically be called from a training pipeline
#         # For now, we'll return a not implemented response
#         raise HTTPException(
#             status_code=status.HTTP_501_NOT_IMPLEMENTED,
#             detail="Model saving should be done through the training pipeline"
#         )
#     except HTTPException:
#         raise
#     except Exception as e:
#         logger.logger.error(f"Failed to save model: {e}")
#         raise HTTPException(
#             status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
#             detail="Failed to save model"
#         )