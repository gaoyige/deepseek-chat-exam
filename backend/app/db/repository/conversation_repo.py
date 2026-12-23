from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Conversation


async def create(
    session: AsyncSession, user_id: int, title: str, model: str
) -> Conversation:
    conv = Conversation(user_id=user_id, title=title, model=model)
    session.add(conv)
    await session.commit()
    await session.refresh(conv)
    return conv


async def list_by_user(session: AsyncSession, user_id: int) -> list[Conversation]:
    result = await session.execute(
        select(Conversation)
        .where(Conversation.user_id == user_id)
        .order_by(Conversation.updated_at.desc(), Conversation.id.desc())
    )
    return list(result.scalars().all())


async def get_owned(
    session: AsyncSession, conversation_id: int, user_id: int
) -> Conversation | None:
    """Return the conversation only when it belongs to user_id."""
    result = await session.execute(
        select(Conversation).where(
            Conversation.id == conversation_id, Conversation.user_id == user_id
        )
    )
    return result.scalar_one_or_none()


async def rename(
    session: AsyncSession, conversation: Conversation, title: str
) -> Conversation:
    conversation.title = title
    session.add(conversation)
    await session.commit()
    await session.refresh(conversation)
    return conversation


async def touch(session: AsyncSession, conversation: Conversation) -> None:
    """Bump updated_at so the conversation sorts to the top of the sidebar."""
    from datetime import datetime

    conversation.updated_at = datetime.now()
    session.add(conversation)
    await session.commit()


async def delete_conversation(session: AsyncSession, conversation: Conversation) -> None:
    await session.execute(
        delete(Conversation).where(Conversation.id == conversation.id)
    )
    await session.commit()
