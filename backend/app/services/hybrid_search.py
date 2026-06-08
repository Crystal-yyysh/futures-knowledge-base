"""
混合检索服务 - RRF融合
"""
from typing import Optional
import numpy as np
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, text

from app.core.config import get_settings
from app.models import KnowledgeChunk, Document
from app.services.embedding import encode_query
from app.services.bm25 import get_bm25_searcher


settings = get_settings()


class HybridSearcher:
    """混合搜索引擎 - RRF融合"""
    
    def __init__(self, rrf_k: int = None):
        self.rrf_k = rrf_k or settings.rrf_k
    
    async def search(
        self,
        query: str,
        db: AsyncSession,
        limit: int = 10,
        sheet_name: Optional[str] = None,
        document_id: Optional[UUID] = None,
    ) -> list[dict]:
        """混合搜索"""
        # 1. Embedding检索
        embedding_results = await self._search_embedding(
            query, db, limit * 2, sheet_name, document_id
        )
        
        # 2. BM25检索
        bm25_results = self._search_bm25(query, limit * 2)
        
        # 3. 结构化字段检索
        struct_results = await self._search_structured(
            query, db, limit * 2, sheet_name, document_id
        )
        
        # 4. RRF融合
        all_results = []
        seen_ids = set()
        
        for results, weight in [
            (embedding_results, 0.4),
            (bm25_results, 0.3),
            (struct_results, 0.3),
        ]:
            for item in results:
                if item["id"] in seen_ids:
                    continue
                seen_ids.add(item["id"])
                # 加权RRF分数
                item["rrf_score"] = item["score"] * weight
                all_results.append(item)
        
        # 按RRF分数排序
        all_results.sort(key=lambda x: x["rrf_score"], reverse=True)
        
        return all_results[:limit]
    
    async def _search_embedding(
        self,
        query: str,
        db: AsyncSession,
        limit: int,
        sheet_name: Optional[str] = None,
        document_id: Optional[UUID] = None,
    ) -> list[dict]:
        """Embedding向量检索"""
        query_embedding = encode_query(query)
        
        # 构建查询
        stmt = select(
            KnowledgeChunk,
            (KnowledgeChunk.content_vector.cosine_distance(query_embedding)).label("distance")
        ).where(KnowledgeChunk.is_active == True)
        
        if sheet_name:
            stmt = stmt.where(KnowledgeChunk.sheet_name == sheet_name)
        if document_id:
            stmt = stmt.where(KnowledgeChunk.document_id == document_id)
        
        stmt = stmt.order_by("distance").limit(limit)
        
        result = await db.execute(stmt)
        rows = result.all()
        
        results = []
        for row in rows:
            chunk = row[0]
            distance = row[1]
            # 转换为相似度分数
            score = 1 / (1 + distance)
            results.append({
                "id": str(chunk.id),
                "document_id": chunk.document_id,
                "sheet_name": chunk.sheet_name,
                "row_num": chunk.row_num,
                "col_name": chunk.col_name,
                "cell_value": chunk.cell_value,
                "content": chunk.content,
                "score": score,
            })
        
        return results
    
    def _search_bm25(
        self,
        query: str,
        limit: int,
    ) -> list[dict]:
        """BM25关键词检索"""
        bm25 = get_bm25_searcher()
        if not bm25.bm25:
            return []
        
        scores = bm25.get_scores(query)
        if len(scores) == 0:
            return []
        
        # 获取top_k
        top_indices = np.argsort(scores)[::-1][:limit]
        
        results = []
        for idx in top_indices:
            if scores[idx] <= 0:
                continue
            
            chunk = {
                "id": bm25.ids[idx],
                "content": bm25.corpus[idx],
                "score": scores[idx],
            }
            results.append(chunk)
        
        return results
    
    async def _search_structured(
        self,
        query: str,
        db: AsyncSession,
        limit: int,
        sheet_name: Optional[str] = None,
        document_id: Optional[UUID] = None,
    ) -> list[dict]:
        """结构化字段精确检索"""
        # 分词
        keywords = query.lower().split()
        
        stmt = select(KnowledgeChunk).where(KnowledgeChunk.is_active == True)
        
        if sheet_name:
            stmt = stmt.where(KnowledgeChunk.sheet_name == sheet_name)
        if document_id:
            stmt = stmt.where(KnowledgeChunk.document_id == document_id)
        
        # 关键词匹配
        for keyword in keywords:
            if len(keyword) < 2:
                continue
            stmt = stmt.where(
                KnowledgeChunk.content.ilike(f"%{keyword}%")
            )
        
        stmt = stmt.limit(limit)
        
        result = await db.execute(stmt)
        chunks = result.scalars().all()
        
        results = []
        for chunk in chunks:
            # 计算匹配分数
            score = sum(1 for kw in keywords if kw in chunk.content.lower())
            results.append({
                "id": str(chunk.id),
                "document_id": chunk.document_id,
                "sheet_name": chunk.sheet_name,
                "row_num": chunk.row_num,
                "col_name": chunk.col_name,
                "cell_value": chunk.cell_value,
                "content": chunk.content,
                "score": float(score),
            })
        
        return results
    
    async def get_sources(
        self,
        results: list[dict],
        db: AsyncSession,
    ) -> list[dict]:
        """获取来源信息"""
        if not results:
            return []
        
        doc_ids = list(set(r["document_id"] for r in results))
        
        stmt = select(Document).where(Document.id.in_(doc_ids))
        result = await db.execute(stmt)
        documents = {str(doc.id): doc for doc in result.scalars().all()}
        
        sources = []
        for r in results:
            doc = documents.get(str(r["document_id"]))
            sources.append({
                "document_id": r["document_id"],
                "document_filename": doc.filename if doc else "未知",
                "sheet_name": r["sheet_name"],
                "row_num": r["row_num"],
                "col_name": r["col_name"],
                "cell_value": r.get("cell_value"),
                "content": r["content"],
                "score": r["score"],
            })
        
        return sources


# 全局混合搜索器
_hybrid_searcher: Optional[HybridSearcher] = None


def get_hybrid_searcher() -> HybridSearcher:
    """获取混合搜索器"""
    global _hybrid_searcher
    if _hybrid_searcher is None:
        _hybrid_searcher = HybridSearcher()
    return _hybrid_searcher


async def hybrid_search(
    query: str,
    db: AsyncSession,
    limit: int = 10,
    sheet_name: Optional[str] = None,
    document_id: Optional[UUID] = None,
) -> list[dict]:
    """混合搜索"""
    return await get_hybrid_searcher().search(
        query, db, limit, sheet_name, document_id
    )