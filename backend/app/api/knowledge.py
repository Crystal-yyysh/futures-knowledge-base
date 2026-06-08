"""
知识检索路由
"""
from uuid import UUID
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_async_db
from app.models import User
from app.schemas import SearchRequest, SearchResponse, SourceReference
from app.services import get_current_user, hybrid_search


router = APIRouter(prefix="/knowledge", tags=["知识检索"])


@router.post("/search", response_model=SearchResponse)
async def search_knowledge(
    request: SearchRequest,
    db: AsyncSession = Depends(get_async_db),
    current_user: User = Depends(get_current_user),
):
    """知识检索"""
    results = await hybrid_search(
        query=request.query,
        db=db,
        limit=request.limit,
        sheet_name=request.sheet_name,
        document_id=request.document_id,
    )
    
    # 获取来源信息
    from app.services.hybrid_search import get_hybrid_searcher
    sources = await get_hybrid_searcher().get_sources(results, db)
    
    return SearchResponse(
        query=request.query,
        total=len(results),
        results=[],
        sources=[SourceReference(**s) for s in sources]
    )


@router.get("/search", response_model=SearchResponse)
async def search_knowledge_get(
    q: str = Query(..., min_length=1, max_length=500),
    limit: int = Query(10, ge=1, le=100),
    sheet: Optional[str] = None,
    document_id: Optional[UUID] = None,
    db: AsyncSession = Depends(get_async_db),
    current_user: User = Depends(get_current_user),
):
    """知识检索GET"""
    results = await hybrid_search(
        query=q,
        db=db,
        limit=limit,
        sheet_name=sheet,
        document_id=document_id,
    )
    
    from app.services.hybrid_search import get_hybrid_searcher
    sources = await get_hybrid_searcher().get_sources(results, db)
    
    return SearchResponse(
        query=q,
        total=len(results),
        results=[],
        sources=[SourceReference(**s) for s in sources]
    )


@router.get("/sheets")
async def list_sheets(
    db: AsyncSession = Depends(get_async_db),
    current_user: User = Depends(get_current_user),
):
    """获取所有Sheet名称"""
    from sqlalchemy import select, func
    from app.models import KnowledgeChunk
    
    stmt = select(func.distinct(KnowledgeChunk.sheet_name)).order_by(
        KnowledgeChunk.sheet_name
    )
    result = await db.execute(stmt)
    sheets = result.scalars().all()
    
    return {"sheets": list(sheets)}


@router.get("/stats")
async def get_stats(
    db: AsyncSession = Depends(get_async_db),
    current_user: User = Depends(get_current_user),
):
    """获取知识库统计"""
    from sqlalchemy import select, func
    from app.models import KnowledgeChunk, Document
    
    # 知识块总数
    chunk_count = await db.scalar(
        select(func.count(KnowledgeChunk.id))
    )
    
    # 文档总数
    doc_count = await db.scalar(
        select(func.count(Document.id)).where(Document.status == "completed")
    )
    
    # Sheet列表
    stmt = select(
        KnowledgeChunk.sheet_name,
        func.count(KnowledgeChunk.id)
    ).group_by(KnowledgeChunk.sheet_name)
    
    result = await db.execute(stmt)
    sheet_stats = [{"sheet": r[0], "count": r[1]} for r in result.all()]
    
    return {
        "total_chunks": chunk_count,
        "total_documents": doc_count,
        "sheets": sheet_stats,
    }