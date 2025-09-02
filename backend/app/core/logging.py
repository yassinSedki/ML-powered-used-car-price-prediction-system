import logging
import logging.handlers
import sys
from pathlib import Path
from typing import Optional

from app.core.config import settings

def setup_logging(log_file: Optional[str] = None) -> None:
    """Setup application logging configuration"""
    
    # Create logs directory if it doesn't exist
    if log_file or settings.LOG_FILE:
        log_path = Path(log_file or settings.LOG_FILE)
        log_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, settings.LOG_LEVEL.upper()))
    
    # Clear existing handlers
    root_logger.handlers.clear()
    
    # Create formatter
    formatter = logging.Formatter(
        fmt=settings.LOG_FORMAT,
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(getattr(logging, settings.LOG_LEVEL.upper()))
    console_handler.setFormatter(formatter)
    root_logger.addHandler(console_handler)
    
    # File handler (if specified)
    if log_file or settings.LOG_FILE:
        file_handler = logging.handlers.RotatingFileHandler(
            filename=log_file or settings.LOG_FILE,
            maxBytes=10 * 1024 * 1024,  # 10MB
            backupCount=5,
            encoding="utf-8"
        )
        file_handler.setLevel(getattr(logging, settings.LOG_LEVEL.upper()))
        file_handler.setFormatter(formatter)
        root_logger.addHandler(file_handler)
    
    # Configure specific loggers
    configure_loggers()
    
    logging.info("Logging configuration completed")

def configure_loggers() -> None:
    """Configure specific loggers for different components"""
    
    # Reduce noise from external libraries in production
    if settings.is_production:
        logging.getLogger("uvicorn").setLevel(logging.WARNING)
        logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
        logging.getLogger("fastapi").setLevel(logging.WARNING)
    
    # Set specific log levels for application components
    logging.getLogger("app.services").setLevel(logging.INFO)
    logging.getLogger("app.api").setLevel(logging.INFO)
    logging.getLogger("app.core").setLevel(logging.INFO)
    
    # Model service logging
    logging.getLogger("app.services.model_service").setLevel(logging.DEBUG if settings.DEBUG else logging.INFO)

def get_logger(name: str) -> logging.Logger:
    """Get a logger instance with the specified name"""
    return logging.getLogger(name)

class LoggerMixin:
    """Mixin class to add logging capability to any class"""
    
    @property
    def logger(self) -> logging.Logger:
        """Get logger instance for this class"""
        return logging.getLogger(f"{self.__class__.__module__}.{self.__class__.__name__}")

# Custom log filters
class HealthCheckFilter(logging.Filter):
    """Filter to exclude health check requests from logs"""
    
    def filter(self, record: logging.LogRecord) -> bool:
        """Filter out health check requests to reduce log noise"""
        if hasattr(record, 'args') and record.args:
            message = str(record.args[0]) if record.args else str(record.msg)
            return '/health' not in message.lower()
        return True

class SensitiveDataFilter(logging.Filter):
    """Filter to remove sensitive data from logs"""
    
    SENSITIVE_FIELDS = ['password', 'token', 'key', 'secret']
    
    def filter(self, record: logging.LogRecord) -> bool:
        """Remove sensitive data from log records"""
        if hasattr(record, 'msg'):
            msg = str(record.msg)
            for field in self.SENSITIVE_FIELDS:
                if field in msg.lower():
                    # Replace sensitive data with asterisks
                    import re
                    pattern = rf'({field}["\']?\s*[:=]\s*["\']?)([^"\',\s}}]+)'
                    record.msg = re.sub(pattern, r'\1***', msg, flags=re.IGNORECASE)
        return True