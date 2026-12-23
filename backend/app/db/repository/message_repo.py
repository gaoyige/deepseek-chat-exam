from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Message


async def list_by_conversation(
    session: AsyncSession, conversation_id: int
) -> list[Message]:
    result = await session.execute(
        select(Message)
        .where(Message.conversation_id == conversation_id)
        .order_by(Message.id.asc())
    )
    return list(result.scalars().all())


async def create(
    session: AsyncSession,
    conversation_id: int,
    role: str,
    content: str,
    reasoning_content: str | None = None,
    model: str | None = None,
) -> Message:
    message = Message(
        conversation_id=conversation_id,
        role=role,
        content=content,
        reasoning_content=reasoning_content,
        model=model,
    )
    session.add(message)
    await session.commit()
    await session.refresh(message)
    return message
