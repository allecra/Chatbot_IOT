"""
Models cho chat system
"""

from pydantic import BaseModel
from typing import Optional, Dict, Any

class ChatRequest(BaseModel):
    """Model cho request từ user"""
    message: str
    user_id: Optional[str] = None
    session_id: Optional[str] = None

class ChatResponse(BaseModel):
    """Model cho response trả về user"""
    message: str
    intent: str
    action_taken: str
    success: bool
    metadata: Optional[Dict[str, Any]] = None

class IntentResult(BaseModel):
    """Model cho kết quả phân tích intent"""
    intent: str  # call, message, open_app, toggle_feature, info
    confidence: float
    entities: Dict[str, Any]
    raw_text: str

class ActionResult(BaseModel):
    """Model cho kết quả thực thi action"""
    success: bool
    action: str
    response_message: str
    requires_device_action: bool = False
    device_command: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None
