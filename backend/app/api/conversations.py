from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import get_current_user
from app.db.base import get_session
from app.db.models import User
from app.db.repository import conversation_repo, message_repo
from app.schemas.conversation import (
    ConversationResponse,
    CreateConversationRequest,
    MessageResponse,
    RenameRequest,
)

router = APIRouter(prefix="/api/conversations", tags=["conversations"])


@router.get("", response_model=list[ConversationResponse])
async def list_conversations(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    return await conversation_repo.list_by_user(session, current_user.id)


@router.post("", response_model=ConversationResponse, status_code=201)
async def create_conversation(
    body: CreateConversationRequest,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    title = (body.title or "").strip() or "新对话"
    return await conversation_repo.create(session, current_user.id, title, body.model)


@router.patch("/{conversation_id}", response_model=ConversationResponse)
async def rename_conversation(
    conversation_id: int,
    body: RenameRequest,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    conversation = await conversation_repo.get_owned(
        session, conversation_id, current_user.id
    )
    if conversation is None:
        raise HTTPException(status_code=404, detail="会话不存在")
    return await conversation_repo.rename(session, conversation, body.title.strip())


@router.delete("/{conversation_id}", status_code=204)
async def delete_conversation(
    conversation_id: int,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    conversation = await conversation_repo.get_owned(
        session, conversation_id, current_user.id
    )
    if conversation is None:
        raise HTTPException(status_code=404, detail="会话不存在")
    await conversation_repo.delete_conversation(session, conversation)
    return Response(status_code=204)


@router.get("/{conversation_id}/messages", response_model=list[MessageResponse])
async def list_messages(
    conversation_id: int,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    conversation = await conversation_repo.get_owned(
        session, conversation_id, current_user.id
    )
    if conversation is None:
        raise HTTPException(status_code=404, detail="会话不存在")
    return await message_repo.list_by_conversation(session, conversation_id)
