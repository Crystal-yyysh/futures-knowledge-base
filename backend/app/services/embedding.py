"""
Embedding服务
"""
from typing import Optional
import numpy as np
from sentence_transformers import SentenceTransformer
import torch

from app.core.config import get_settings


settings = get_settings()

# 全局模型
_model: Optional[SentenceTransformer] = None


def get_embedding_model() -> SentenceTransformer:
    """获取Embedding模型"""
    global _model
    if _model is None:
        _model = SentenceTransformer(settings.embedding_model)
        # 设置设备
        if torch.cuda.is_available():
            _model = _model.to("cuda")
    return _model


def encode_texts(texts: list[str], batch_size: int = 32) -> np.ndarray:
    """批量编码文本"""
    model = get_embedding_model()
    embeddings = model.encode(
        texts,
        batch_size=batch_size,
        show_progress_bar=False,
        normalize_embeddings=True,
    )
    return embeddings


def encode_query(query: str) -> np.ndarray:
    """编码查询"""
    return encode_texts([query])[0]


def get_embedding_dimension() -> int:
    """获取Embedding维度"""
    return settings.embedding_dimension