"""
知识块模型
"""
import uuid
import numpy as np
from datetime import datetime
from typing import Optional
from sqlalchemy import String, Integer, Text, Boolean, DateTime, ForeignKey, Index
from sqlalchemy.dialects.postgresql import UUID, ARRAY, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class KnowledgeChunk(Base):
    """知识块模型"""
    __tablename__ = "knowledge_chunks"
    
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), 
        primary_key=True, 
        default=uuid.uuid4
    )
    document_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), 
        ForeignKey("documents.id", ondelete="CASCADE"),
        nullable=False
    )
    sheet_name: Mapped[str] = mapped_column(String(100), nullable=False)
    row_num: Mapped[int] = mapped_column(Integer, nullable=False)
    col_name: Mapped[str] = mapped_column(String(100), nullable=False)
    cell_value: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    content_vector: Mapped[Optional[np.ndarray]] = mapped_column(
        "vector", 
        nullable=True
    )
    keywords: Mapped[Optional[list[str]]] = mapped_column(
        ARRAY(String), 
        nullable=True
    )
    metadata: Mapped[Optional[dict]] = mapped_column(
        JSONB, 
        default={}
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), 
        default=datetime.utcnow
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), 
        default=datetime.utcnow, 
        onupdate=datetime.utcnow
    )
    
    # 关系
    document: Mapped["Document"] = relationship(
        "Document", 
        back_populates="knowledge_chunks"
    )
    
    __table_args__ = (
        Index("idx_knowledge_document_sheet", "document_id", "sheet_name"),
        Index("idx_knowledge_updated_at", "updated_at"),
    )
    
    def __repr__(self) -> str:
        return f"<KnowledgeChunk(id={self.id}, sheet={self.sheet_name}, row={self.row_num})>"