"""Orchestrates one streaming chat turn."""

from collections.abc import AsyncIterator

from app.core.config import get_settings
from app.db.base import get_session_factory
from app.db.repository import conversation_repo, message_repo
from app.llm.base import ChatEvent, ChatRequest
from app.llm.registry import get_provider_for_model
from app.services.context import build_context, derive_title

DEFAULT_TITLE = "新对话"


async def stream_chat(
    user_id: int,
    conversation_id: int,
    content: str,
    model: str,
    thinking: bool,
    web_search: bool,
) -> AsyncIterator[ChatEvent]:
    """Persist the turn and relay provider events to the caller."""
    settings = get_settings()
    factory = get_session_factory()

    async with factory() as session:
        conversation = await conversation_repo.get_owned(
            session, conversation_id, user_id
        )
        if conversation is None:
            yield ChatEvent("error", {"message": "会话不存在或无权访问"})
            return

        history = await message_repo.list_by_conversation(session, conversation_id)
        is_first_turn = not history

        await message_repo.create(
            session, conversation_id, "user", content, None, model
        )
        context = build_context(history, settings.context_max_messages)
        context.append({"role": "user", "content": content})

        provider = get_provider_for_model(model)
        request = ChatRequest(
            messages=context, model=model, thinking=thinking, web_search=web_search
        )

        answer_parts: list[str] = []
        reasoning_parts: list[str] = []
        failed = False

        async for event in provider.stream(request):
            if event.type == "content":
                answer_parts.append(event.data.get("text", ""))
            elif event.type == "reasoning":
                reasoning_parts.append(event.data.get("text", ""))
            elif event.type == "error":
                failed = True
                yield event
                return
            elif event.type == "done":
                continue
            yield event

        answer = "".join(answer_parts)
        reasoning = "".join(reasoning_parts)

        if answer or reasoning:
            await message_repo.create(
                session,
                conversation_id,
                "assistant",
                answer,
                reasoning or None,
                model,
            )

        if is_first_turn and conversation.title in (DEFAULT_TITLE, "", None):
            title = derive_title(content)
            await conversation_repo.rename(session, conversation, title)
            yield ChatEvent("title", {"title": title})

        await conversation_repo.touch(session, conversation)
        yield ChatEvent("done", {"failed": failed})
