import json

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import get_current_user
from app.db.base import get_session
from app.db.models import User
from app.db.repository import conversation_repo
from app.schemas.chat import ChatBody
from app.services.chat_service import stream_chat

router = APIRouter(prefix="/api", tags=["chat"])


@router.post("/chat")
async def chat(
    body: ChatBody,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    conversation = await conversation_repo.get_owned(
        session, body.conversation_id, current_user.id
    )
    if conversation is None:
        raise HTTPException(status_code=404, detail="会话不存在")

    async def event_stream():
        try:
            async for event in stream_chat(
                user_id=current_user.id,
                conversation_id=body.conversation_id,
                content=body.content,
                model=body.model,
                thinking=body.thinking,
                web_search=body.web_search,
            ):
                payload = json.dumps(
                    {"type": event.type, "data": event.data}, ensure_ascii=False
                )
                yield f"data: {payload}\n\n"
        except Exception as exc:  # never leave the client hanging
            payload = json.dumps(
                {"type": "error", "data": {"message": str(exc)}}, ensure_ascii=False
            )
            yield f"data: {payload}\n\n"
        yield "data: " + json.dumps({"type": "end", "data": {}}) + "\n\n"

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
