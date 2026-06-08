"""
API路由包
"""
from app.api.auth import router as auth_router
from app.api.document import router as document_router
from app.api.knowledge import router as knowledge_router
from app.api.chat import router as chat_router

__all__ = [
    "auth_router",
    "document_router",
    "knowledge_router",
    "chat_router",
]