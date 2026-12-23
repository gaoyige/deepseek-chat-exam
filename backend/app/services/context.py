"""Conversation memory: turn stored messages into model context."""

from app.db.models import Message


def build_context(history: list[Message], max_messages: int) -> list[dict]:
    """Map stored messages to chat messages, keeping only the most recent ones.

    reasoning_content is deliberately left out: DeepSeek ignores prior-turn
    reasoning when no tools are declared, so keeping it out matches the API and
    saves context budget.
    """
    recent = history[-max_messages:] if max_messages > 0 else history
    return [{"role": m.role, "content": m.content} for m in recent]


def derive_title(content: str, limit: int = 20) -> str:
    """Build a conversation title from the first user message."""
    text = " ".join(content.strip().split())
    if not text:
        return "新对话"
    return text[:limit]
