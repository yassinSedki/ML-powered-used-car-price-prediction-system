from fastapi import Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Optional
import os
from .config import get_settings
from .exceptions import UnauthorizedError

settings = get_settings()
security = HTTPBearer(auto_error=False)

def get_api_key(credentials: Optional[HTTPAuthorizationCredentials] = Depends(security)) -> str:
    """
    Validate API key for protected endpoints.
    
    This is a simple API key authentication mechanism.
    In production, consider using more robust authentication like JWT tokens.
    """
    # Get API key from environment or settings
    valid_api_key = os.getenv("API_KEY", settings.SECRET_KEY)
    
    if not credentials:
        raise UnauthorizedError(
            detail="API key required",
            headers={"WWW-Authenticate": "Bearer"}
        )
    
    if credentials.credentials != valid_api_key:
        raise UnauthorizedError(
            detail="Invalid API key",
            headers={"WWW-Authenticate": "Bearer"}
        )
    
    return credentials.credentials

def verify_admin_access(api_key: str = Depends(get_api_key)) -> bool:
    """
    Verify admin access for sensitive operations.
    
    This can be extended to check for specific admin privileges.
    """
    # In a real implementation, you might check against a database
    # or verify specific admin tokens
    return True