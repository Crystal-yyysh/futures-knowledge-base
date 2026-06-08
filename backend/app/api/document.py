"""
文档管理路由
"""
import os
import hashlib
import shutil
from uuid import UUID
from pathlib import Path
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, update

from app.core.config import get_settings
from app.core.database import get_async_db
from app.models import Document, User
from app.schemas import (
    DocumentCreate,
    DocumentUpdate,
    DocumentResponse,
    DocumentListResponse,
    DocumentDeleteResponse,
)
from app.services import get_current_user, require_admin
from app.services.excel_processor import calculate_file_hash, process_document


settings = get_settings()
router = APIRouter(prefix="/documents", tags=["文档管理"])

# 上传目录
UPLOAD_DIR = Path("/data/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


@router.post("/upload", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_async_db),
    current_user: User = Depends(get_current_user),
):
    """上传文档"""
    # 验证文件类型
    if not file.filename.endswith(('.xlsx', '.xls')):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="只支持Excel文件(.xlsx, .xls)"
        )
    
    # 生成唯一文件名
    file_ext = os.path.splitext(file.filename)[1]
    file_hash = hashlib.sha256()
    content = await file.read()
    file_hash.update(content)
    file_hash_str = file_hash.hexdigest()[:16]
    
    unique_filename = f"{file_hash_str}{file_ext}"
    file_path = UPLOAD_DIR / unique_filename
    
    # 保存文件
    with open(file_path, "wb") as f:
        f.write(content)
    
    # 重新读取用于计算哈希
    file_hash_full = calculate_file_hash(str(file_path))
    
    # 检查是否已存在
    result = await db.execute(
        select(Document).where(Document.file_hash == file_hash_full)
    )
    existing_doc = result.scalar_one_or_none()
    
    if existing_doc:
        # 删除刚上传的文件
        os.remove(file_path)
        # 返回已存在的文档
        return existing_doc
    
    # 创建文档记录
    document = Document(
        filename=unique_filename,
        original_filename=file.filename,
        file_path=str(file_path),
        file_size=len(content),
        file_hash=file_hash_full,
        upload_user_id=current_user.id,
        status="pending",
    )
    db.add(document)
    await db.commit()
    await db.refresh(document)
    
    # 异步处理文档（不等待）
    try:
        await process_document(document.id, str(file_path), db)
    except Exception as e:
        print(f"文档处理失败: {e}")
    
    return document


@router.get("", response_model=DocumentListResponse)
async def list_documents(
    page: int = 1,
    page_size: int = 20,
    status_filter: Optional[str] = None,
    db: AsyncSession = Depends(get_async_db),
    current_user: User = Depends(get_current_user),
):
    """文档列表"""
    offset = (page - 1) * page_size
    
    # 构建查询
    stmt = select(Document)
    
    if status_filter:
        stmt = stmt.where(Document.status == status_filter)
    
    stmt = stmt.order_by(Document.created_at.desc()).offset(offset).limit(page_size)
    
    result = await db.execute(stmt)
    documents = result.scalars().all()
    
    # 统计总数
    count_stmt = select(func.count(Document.id))
    if status_filter:
        count_stmt = count_stmt.where(Document.status == status_filter)
    
    total = await db.scalar(count_stmt)
    
    return DocumentListResponse(
        total=total,
        items=[DocumentResponse.model_validate(d) for d in documents]
    )


@router.get("/{doc_id}", response_model=DocumentResponse)
async def get_document(
    doc_id: UUID,
    db: AsyncSession = Depends(get_async_db),
    current_user: User = Depends(get_current_user),
):
    """获取文档详情"""
    result = await db.execute(
        select(Document).where(Document.id == doc_id)
    )
    document = result.scalar_one_or_none()
    
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="文档不存在"
        )
    
    return document


@router.delete("/{doc_id}", response_model=DocumentDeleteResponse)
async def delete_document(
    doc_id: UUID,
    db: AsyncSession = Depends(get_async_db),
    current_user: User = Depends(require_admin),
):
    """删除文档"""
    result = await db.execute(
        select(Document).where(Document.id == doc_id)
    )
    document = result.scalar_one_or_none()
    
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="文档不存在"
        )
    
    # 删除文件
    if os.path.exists(document.file_path):
        os.remove(document.file_path)
    
    # 删除数据库记录
    await db.delete(document)
    await db.commit()
    
    return DocumentDeleteResponse(
        id=doc_id,
        message="文档删除成功"
    )


@router.post("/{doc_id}/reindex")
async def reindex_document(
    doc_id: UUID,
    db: AsyncSession = Depends(get_async_db),
    current_user: User = Depends(require_admin),
):
    """重新索引文档"""
    result = await db.execute(
        select(Document).where(Document.id == doc_id)
    )
    document = result.scalar_one_or_none()
    
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="文档不存在"
        )
    
    if not os.path.exists(document.file_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="文件不存在"
        )
    
    # 删除旧知识块
    await db.execute(
        update(Document)
        .where(Document.id == doc_id)
        .values(status="pending")
    )
    await db.commit()
    
    # 重新处理
    await process_document(doc_id, document.file_path, db)
    
    return {"message": "文档重新索引成功"}


@router.post("/{doc_id}/versions/{version}/restore")
async def restore_version(
    doc_id: UUID,
    version: int,
    db: AsyncSession = Depends(get_async_db),
    current_user: User = Depends(require_admin),
):
    """恢复版本"""
    # TODO: 实现版本恢复
    return {"message": "版本恢复功能开发中"}