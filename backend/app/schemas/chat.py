"""
聊天Schema
"""
from datetime import datetime
from typing import Optional, Any
from uuid import UUID
from pydantic import BaseModel, Field, ConfigDict


# 会话创建
class SessionCreate(BaseModel):
    title: Optional[str] = None


# 会话更新
class SessionUpdate(BaseModel):
    title: Optional[str] = None
    is_active: Optional[bool] = None


# 会话响应
class SessionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID
    user_id: UUID
    title: Optional[str]
    is_active: bool
    created_at: datetime
    updated_at: datetime


# 消息创建
class MessageCreate(BaseModel):
    session_id: UUID
    role: str
    content: str
    sources: Optional[list[dict[str, Any]]] = []


# 消息响应
class MessageResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID
    session_id: UUID
    role: str
    content: str
    sources: list[dict[str, Any]]
    created_at: datetime


# 聊天请求
class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)
    session_id: Optional[UUID] = None


# 聊天响应
class ChatResponse(BaseModel):
    message: str
    session_id: UUID
    sources: list[dict[str, Any]] = []


# 历史消息响应
class ChatHistoryResponse(BaseModel):
    session: SessionResponse
    messages: list[MessageResponse]