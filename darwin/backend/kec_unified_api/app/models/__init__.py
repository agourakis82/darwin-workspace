# Models package for KEC Unified API

from pydantic import BaseModel
from typing import Any, Optional, Dict, List

class BaseResponse(BaseModel):
    """Base response model for API endpoints"""
    success: bool
    message: Optional[str] = None
    data: Optional[Any] = None
    error: Optional[str] = None

class ErrorResponse(BaseModel):
    """Error response model"""
    success: bool = False
    error: str
    details: Optional[Dict[str, Any]] = None

class SuccessResponse(BaseModel):
    """Success response model"""
    success: bool = True
    message: str
    data: Optional[Any] = None

__all__ = [
    "BaseResponse",
    "ErrorResponse",
    "SuccessResponse",
]
