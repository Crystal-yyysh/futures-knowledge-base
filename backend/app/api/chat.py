"""
聊天路由
"""
from uuid import UUID
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import get_async_db
from app.models import User, Session, Message
from app.schemas import (
    SessionCreate,
    SessionUpdate,
    SessionResponse,
    MessageResponse,
    ChatRequest,
    ChatResponse,
    ChatHistoryResponse,
)
from app.services import get_current_user, hybrid_search


router = APIRouter(prefix="/chat", tags=["聊天"])


@router.post("", response_model=SessionResponse)
async def create_session(
    session_data: SessionCreate,
    db: AsyncSession = Depends(get_async_db),
    current_user: User = Depends(get_current_user),
):
    """创建会话"""
    session = Session(
        user_id=current_user.id,
        title=session_data.title or "新会话",
    )
    db.add(session)
    await db.commit()
    await db.refresh(session)
    
    return session


@router.get("", response_model=list[SessionResponse])
async def list_sessions(
    db: AsyncSession = Depends(get_async_db),
    current_user: User = Depends(get_current_user),
):
    """会话列表"""
    result = await db.execute(
        select(Session)
        .where(Session.user_id == current_user.id)
        .order_by(Session.updated_at.desc())
    )
    sessions = result.scalars().all()
    
    return sessions


@router.get("/{session_id}", response_model=ChatHistoryResponse)
async def get_session_history(
    session_id: UUID,
    db: AsyncSession = Depends(get_async_db),
    current_user: User = Depends(get_current_user),
):
    """获取会话历史"""
    result = await db.execute(
        select(Session).where(
            Session.id == session_id,
            Session.user_id == current_user.id
        )
    )
    session = result.scalar_one_or_none()
    
    if not session:
        raise HTTPException(
            status_code=404,
            detail="会话不存在"
        )
    
    # 获取消息
    result = await db.execute(
        select(Message)
        .where(Message.session_id == session_id)
        .order_by(Message.created_at)
    )
    messages = result.scalars().all()
    
    return ChatHistoryResponse(
        session=session,
        messages=messages
    )


@router.post("/message", response_model=ChatResponse)
async def send_message(
    request: ChatRequest,
    db: AsyncSession = Depends(get_async_db),
    current_user: User = Depends(get_current_user),
):
    """发送消息"""
    # 获取或创建会话
    if request.session_id:
        result = await db.execute(
            select(Session).where(
                Session.id == request.session_id,
                Session.user_id == current_user.id
            )
        )
        session = result.scalar_one_or_none()
        if not session:
            raise HTTPException(
                status_code=404,
                detail="会话不存在"
            )
    else:
        # 创建新会话
        session = Session(
            user_id=current_user.id,
            title=request.message[:50] + "..." if len(request.message) > 50 else request.message,
        )
        db.add(session)
        await db.commit()
        await db.refresh(session)
    
    # 保存用户消息
    user_message = Message(
        session_id=session.id,
        role="user",
        content=request.message,
    )
    db.add(user_message)
    await db.commit()
    
    # 检索知识
    results = await hybrid_search(
        query=request.message,
        db=db,
        limit=5,
    )
    
    # 获取来源
    from app.services.hybrid_search import get_hybrid_searcher
    sources = await get_hybrid_searcher().get_sources(results, db)
    
    # 生成回答
    answer = await generate_answer(request.message, sources)
    
    # 保存助手消息
    assistant_message = Message(
        session_id=session.id,
        role="assistant",
        content=answer,
        sources=sources,
    )
    db.add(assistant_message)
    
    # 更新会话时间
    session.updated_at = func_now()
    await db.commit()
    
    return ChatResponse(
        message=answer,
        session_id=session.id,
        sources=sources,
    )


def func_now():
    """获取当前时间"""
    from sqlalchemy import text
    return text("CURRENT_TIMESTAMP")


async def generate_answer(query: str, sources: list) -> str:
    """生成回答"""
    if not sources:
        return "抱歉，我在知识库中未找到相关信息。您可以尝试更换提问方式或联系管理员。"
    
    # 构建上下文
    context_parts = []
    for i, s in enumerate(sources[:3], 1):
        context_parts.append(
            f"{i}. {s.get('content', '')}"
        )
    
    context = "\n\n".join(context_parts)
    
    # 简单回答生成
    answer = f"""根据知识库检索结果，以下是您问题的答案：

{context}

如有更多问题，欢迎继续提问！"""
    
    return answer


@router.delete("/{session_id}")
async def delete_session(
    session_id: UUID,
    db: AsyncSession = Depends(get_async_db),
    current_user: User = Depends(get_current_user),
):
    """删除会话"""
    result = await db.execute(
        select(Session).where(
            Session.id == session_id,
            Session.user_id == current_user.id
        )
    )
    session = result.scalar_one_or_none()
    
    if not session:
        raise HTTPException(
            status_code=404,
            detail="会话不存在"
        )
    
    await db.delete(session)
    await db.commit()
    
    return {"message": "会话删除成功"}