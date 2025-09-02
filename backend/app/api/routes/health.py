from fastapi import APIRouter, Depends
from typing import Dict, Any
from datetime import datetime
import time
import psutil
import os
import asyncio

from ...models.schemas import HealthCheckResponse, HealthStatus, ComponentHealth
from ...services.model_service import ModelService, model_service
from ...core.logging import get_logger
from ...core.config import get_settings

settings = get_settings()
router = APIRouter(prefix="/health", tags=["health"])
logger = get_logger(__name__)

# Track application start time
start_time = time.time()

@router.get(
    "/",
    response_model=HealthCheckResponse,
    summary="Health check",
    description="Check the overall health of the API and its components",
    responses={
        200: {"description": "Health check completed"}
    }
)
async def health_check() -> HealthCheckResponse:
    """Perform a comprehensive health check"""
    
    try:
        logger.info("Performing health check")
        
        # Calculate uptime
        uptime_seconds = time.time() - start_time
        
        # Check individual components
        components = {}
        overall_status = HealthStatus.HEALTHY
        
        # Check model service
        model_health = await _check_model_health()
        components["model"] = ComponentHealth(**model_health)
        
        if model_health["status"] != HealthStatus.HEALTHY:
            overall_status = HealthStatus.DEGRADED
        
        # Check system resources
        system_health = await _check_system_health()
        components["system"] = ComponentHealth(**system_health)
        
        if system_health["status"] != HealthStatus.HEALTHY:
            if overall_status == HealthStatus.HEALTHY:
                overall_status = HealthStatus.DEGRADED
            elif system_health["status"] == HealthStatus.UNHEALTHY:
                overall_status = HealthStatus.UNHEALTHY
        
        # Check API responsiveness
        api_health = await _check_api_health()
        components["api"] = ComponentHealth(**api_health)
        
        if api_health["status"] != HealthStatus.HEALTHY:
            if overall_status == HealthStatus.HEALTHY:
                overall_status = HealthStatus.DEGRADED
            elif api_health["status"] == HealthStatus.UNHEALTHY:
                overall_status = HealthStatus.UNHEALTHY
        
        response = HealthCheckResponse(
            status=overall_status,
            timestamp=datetime.utcnow(),
            version=settings.PROJECT_VERSION,
            uptime_seconds=uptime_seconds,
            components=components
        )
        
        logger.info(f"Health check completed: {overall_status}")
        return response
        
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        
        # Return unhealthy status
        return HealthCheckResponse(
            status=HealthStatus.UNHEALTHY,
            timestamp=datetime.utcnow(),
            version=settings.PROJECT_VERSION,
            uptime_seconds=time.time() - start_time,
            components={
                "error": ComponentHealth(
                    status=HealthStatus.UNHEALTHY,
                    message=f"Health check failed: {str(e)}",
                    last_check=datetime.utcnow(),
                    response_time_ms=None
                )
            }
        )

@router.get(
    "/ready",
    summary="Readiness check",
    description="Check if the API is ready to serve requests",
    responses={
        200: {"description": "API is ready"},
        503: {"description": "API is not ready"}
    }
)
async def readiness_check() -> Dict[str, Any]:
    """Check if the API is ready to serve requests"""
    
    try:
        # Check if model is loaded
        if not model_service.is_loaded:
            logger.warning("Readiness check failed: Model not loaded")
            return {
                "ready": False,
                "message": "Model not loaded",
                "timestamp": datetime.utcnow().isoformat()
            }
        
        # Perform a quick model health check
        model_health = await model_service.health_check()
        
        if model_health["status"] == "unhealthy":
            logger.warning("Readiness check failed: Model unhealthy")
            return {
                "ready": False,
                "message": f"Model unhealthy: {model_health.get('message', 'Unknown error')}",
                "timestamp": datetime.utcnow().isoformat()
            }
        
        logger.info("Readiness check passed")
        return {
            "ready": True,
            "message": "API is ready to serve requests",
            "timestamp": datetime.utcnow().isoformat(),
            "model_version": model_service.model_version
        }
        
    except Exception as e:
        logger.error(f"Readiness check failed: {str(e)}")
        return {
            "ready": False,
            "message": f"Readiness check failed: {str(e)}",
            "timestamp": datetime.utcnow().isoformat()
        }

@router.get(
    "/live",
    summary="Liveness check",
    description="Check if the API is alive and responding",
    responses={
        200: {"description": "API is alive"}
    }
)
async def liveness_check() -> Dict[str, Any]:
    """Simple liveness check"""
    
    return {
        "alive": True,
        "timestamp": datetime.utcnow().isoformat(),
        "uptime_seconds": time.time() - start_time
    }

@router.get(
    "/metrics",
    summary="System metrics",
    description="Get detailed system metrics and performance data",
    responses={
        200: {"description": "Metrics retrieved"}
    }
)
async def get_metrics() -> Dict[str, Any]:
    """Get system metrics"""
    
    try:
        # CPU metrics
        cpu_percent = psutil.cpu_percent(interval=1)
        cpu_count = psutil.cpu_count()
        
        # Memory metrics
        memory = psutil.virtual_memory()
        memory_percent = memory.percent
        memory_available_gb = memory.available / (1024**3)
        memory_total_gb = memory.total / (1024**3)
        
        # Disk metrics
        disk = psutil.disk_usage('/')
        disk_percent = disk.percent
        disk_free_gb = disk.free / (1024**3)
        disk_total_gb = disk.total / (1024**3)
        
        # Process metrics
        process = psutil.Process(os.getpid())
        process_memory_mb = process.memory_info().rss / (1024**2)
        process_cpu_percent = process.cpu_percent()
        
        # Model metrics
        model_info = model_service.get_model_info() if model_service.is_loaded else {}
        
        metrics = {
            "timestamp": datetime.utcnow().isoformat(),
            "uptime_seconds": time.time() - health_routes.start_time,
            "system": {
                "cpu": {
                    "usage_percent": cpu_percent,
                    "core_count": cpu_count
                },
                "memory": {
                    "usage_percent": memory_percent,
                    "available_gb": round(memory_available_gb, 2),
                    "total_gb": round(memory_total_gb, 2)
                },
                "disk": {
                    "usage_percent": disk_percent,
                    "free_gb": round(disk_free_gb, 2),
                    "total_gb": round(disk_total_gb, 2)
                }
            },
            "process": {
                "memory_mb": round(process_memory_mb, 2),
                "cpu_percent": process_cpu_percent,
                "pid": os.getpid()
            },
            "model": model_info
        }
        
        return metrics
        
    except Exception as e:
        health_routes.logger.error(f"Failed to get metrics: {str(e)}")
        return {
            "error": f"Failed to retrieve metrics: {str(e)}",
            "timestamp": datetime.utcnow().isoformat()
        }

# Helper functions
async def _check_model_health() -> Dict[str, Any]:
    """Check model service health"""
    
    try:
        if not model_service.is_loaded:
            return {
                "status": HealthStatus.UNHEALTHY,
                "message": "Model not loaded",
                "last_check": datetime.utcnow(),
                "response_time_ms": None
            }
        
        # Perform model health check
        health_result = await model_service.health_check()
        
        # Convert string status to enum
        status_map = {
            "healthy": HealthStatus.HEALTHY,
            "degraded": HealthStatus.DEGRADED,
            "unhealthy": HealthStatus.UNHEALTHY
        }
        
        return {
            "status": status_map.get(health_result["status"], HealthStatus.UNHEALTHY),
            "message": health_result.get("message", "Model health check completed"),
            "last_check": health_result.get("last_check", datetime.utcnow()),
            "response_time_ms": health_result.get("response_time_ms")
        }
        
    except Exception as e:
        return {
            "status": HealthStatus.UNHEALTHY,
            "message": f"Model health check failed: {str(e)}",
            "last_check": datetime.utcnow(),
            "response_time_ms": None
        }

async def _check_system_health() -> Dict[str, Any]:
    """Check system resource health"""
    
    try:
        start_time = time.time()
        
        # Check CPU usage
        cpu_percent = psutil.cpu_percent(interval=0.1)
        
        # Check memory usage
        memory = psutil.virtual_memory()
        memory_percent = memory.percent
        
        # Check disk usage
        disk = psutil.disk_usage('/')
        disk_percent = disk.percent
        
        # Determine status based on resource usage
        status = HealthStatus.HEALTHY
        messages = []
        
        if cpu_percent > 90:
            status = HealthStatus.UNHEALTHY
            messages.append(f"High CPU usage: {cpu_percent:.1f}%")
        elif cpu_percent > 70:
            status = HealthStatus.DEGRADED
            messages.append(f"Elevated CPU usage: {cpu_percent:.1f}%")
        
        if memory_percent > 90:
            status = HealthStatus.UNHEALTHY
            messages.append(f"High memory usage: {memory_percent:.1f}%")
        elif memory_percent > 80:
            if status == HealthStatus.HEALTHY:
                status = HealthStatus.DEGRADED
            messages.append(f"Elevated memory usage: {memory_percent:.1f}%")
        
        if disk_percent > 95:
            status = HealthStatus.UNHEALTHY
            messages.append(f"High disk usage: {disk_percent:.1f}%")
        elif disk_percent > 85:
            if status == HealthStatus.HEALTHY:
                status = HealthStatus.DEGRADED
            messages.append(f"Elevated disk usage: {disk_percent:.1f}%")
        
        message = "; ".join(messages) if messages else "System resources are healthy"
        response_time = (time.time() - start_time) * 1000
        
        return {
            "status": status,
            "message": message,
            "last_check": datetime.utcnow(),
            "response_time_ms": response_time
        }
        
    except Exception as e:
        return {
            "status": HealthStatus.UNHEALTHY,
            "message": f"System health check failed: {str(e)}",
            "last_check": datetime.utcnow(),
            "response_time_ms": None
        }

async def _check_api_health() -> Dict[str, Any]:
    """Check API responsiveness"""
    
    try:
        start_time = time.time()
        
        # Simple responsiveness test
        test_data = {"test": "health_check"}
        
        # Simulate a quick operation
        await _simulate_api_operation()
        
        response_time = (time.time() - start_time) * 1000
        
        # Determine status based on response time
        if response_time > 5000:  # 5 seconds
            status = HealthStatus.UNHEALTHY
            message = f"API response time too slow: {response_time:.1f}ms"
        elif response_time > 1000:  # 1 second
            status = HealthStatus.DEGRADED
            message = f"API response time elevated: {response_time:.1f}ms"
        else:
            status = HealthStatus.HEALTHY
            message = f"API responding normally: {response_time:.1f}ms"
        
        return {
            "status": status,
            "message": message,
            "last_check": datetime.utcnow(),
            "response_time_ms": response_time
        }
        
    except Exception as e:
        return {
            "status": HealthStatus.UNHEALTHY,
            "message": f"API health check failed: {str(e)}",
            "last_check": datetime.utcnow(),
            "response_time_ms": None
        }

async def _simulate_api_operation():
    """Simulate a quick API operation for health checking"""
    import asyncio
    await asyncio.sleep(0.01)  # 10ms delay to simulate work