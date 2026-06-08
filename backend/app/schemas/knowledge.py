"""
知识块Schema
"""
from datetime import datetime
from typing import Optional, Any
from uuid import UUID
from pydantic import BaseModel, Field, ConfigDict


# 知识块创建
class KnowledgeChunkCreate(BaseModel):
    document_id: UUID
    sheet_name: str
    row_num: int
    col_name: str
    cell_value: Optional[str] = None
    content: str
    keywords: Optional[list[str]] = None
    metadata: Optional[dict[str, Any]] = None


# 知识块响应
class KnowledgeChunkResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID
    document_id: UUID
    sheet_name: str
    row_num: int
    col_name: str
    cell_value: Optional[str]
    content: str
    keywords: Optional[list[str]]
    metadata: dict[str, Any]
    is_active: bool
    created_at: datetime
    updated_at: datetime


# 知识块列表响应
class KnowledgeChunkListResponse(BaseModel):
    total: int
    items: list[KnowledgeChunkResponse]


# 搜索请求
class SearchRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=500)
    limit: int = Field(10, ge=1, le=100)
    offset: int = Field(0, ge=0)
    sheet_name: Optional[str] = None
    document_id: Optional[UUID] = None


# 搜索结果
class SourceReference(BaseModel):
    """来源引用"""
    document_id: UUID
    document_filename: str
    sheet_name: str
    row_num: int
    col_name: str
    cell_value: Optional[str]
    content: str
    score: float


# 搜索响应
class SearchResponse(BaseModel):
    query: str
    total: int
    results: list[KnowledgeChunkResponse]
    sources: list[SourceReference]