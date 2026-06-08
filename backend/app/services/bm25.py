"""
BM25检索服务
"""
from typing import Optional
import numpy as np
from rank_bm25 import BM25Okapi

from app.core.config import get_settings


settings = get_settings()


class BM25Searcher:
    """BM25搜索引擎"""
    
    def __init__(self, k1: float = None, b: float = None):
        self.k1 = k1 or settings.bm25_k1
        self.b = b or settings.bm25_b
        self.corpus: list[str] = []
        self.ids: list[str] = []
        self.bm25: Optional[BM25Okapi] = None
    
    def build(self, texts: list[str], ids: list[str]) -> None:
        """构建索引"""
        self.corpus = texts
        self.ids = ids
        # 分词
        tokenized_corpus = [doc.lower().split() for doc in texts]
        self.bm25 = BM25Okapi(tokenized_corpus, k1=self.k1, b=self.b)
    
    def search(self, query: str, top_k: int = 10) -> list[tuple[str, float]]:
        """搜索"""
        if not self.bm25:
            return []
        
        query_tokens = query.lower().split()
        scores = self.bm25.get_scores(query_tokens)
        
        # 获取top_k
        top_indices = np.argsort(scores)[::-1][:top_k]
        
        results = []
        for idx in top_indices:
            if scores[idx] > 0:
                results.append((self.ids[idx], scores[idx]))
        
        return results
    
    def get_scores(self, query: str) -> np.ndarray:
        """获取查询的所有分数"""
        if not self.bm25:
            return np.array([])
        
        query_tokens = query.lower().split()
        return self.bm25.get_scores(query_tokens)


# 全局BM25搜索器
_bm25_searcher: Optional[BM25Searcher] = None


def get_bm25_searcher() -> BM25Searcher:
    """获取BM25搜索器"""
    global _bm25_searcher
    if _bm25_searcher is None:
        _bm25_searcher = BM25Searcher()
    return _bm25_searcher


def build_bm25_index(texts: list[str], ids: list[str]) -> None:
    """构建BM25索引"""
    global _bm25_searcher
    _bm25_searcher = BM25Searcher()
    _bm25_searcher.build(texts, ids)


def search_bm25(query: str, top_k: int = 10) -> list[tuple[str, float]]:
    """BM25搜索"""
    return get_bm25_searcher().search(query, top_k)