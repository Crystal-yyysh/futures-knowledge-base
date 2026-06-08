"""
文档Schema
"""
from datetime import datetime
from typing import Optional
from uuid import UUID
from pydantic import BaseModel, Field, ConfigDict


# 文档创建
class DocumentCreate(BaseModel):
    filename: str
    original_filename: str
    file_path: str
    file_size: Optional[int] = None
    file_hash: Optional[str] = None
    sheet_count: int = 0


# 文档更新
class DocumentUpdate(BaseModel):
    filename: Optional[str] = None
    status: Optional[str] = None
    sheet_count: Optional[int] = None


# 文档响应
class DocumentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID
    filename: str
    original_filename: str
    file_path: str
    file_size: Optional[int]
    file_hash: Optional[str]
    sheet_count: int
    status: str
    upload_user_id: Optional[UUID]
    created_at: datetime
    updated_at: datetime
    processed_at: Optional[datetime]


# 文档列表响应
class DocumentListResponse(BaseModel):
    total: int
    items: list[DocumentResponse]


# 文档删除响应
class DocumentDeleteResponse(BaseModel):
    id: UUID
    message: str