"""Provider-agnostic chat primitives.

Adding another model vendor means writing one class that satisfies ChatProvider
and registering it in app.llm.registry. Nothing else in the app changes.
"""

from collections.abc import AsyncIterator
from dataclasses import dataclass, field
from typing import Literal, Protocol

ChatEventType = Literal["reasoning", "content", "search", "title", "done", "error"]


@dataclass
class ChatEvent:
    type: ChatEventType
    data: dict = field(default_factory=dict)


@dataclass
class ChatRequest:
    messages: list[dict]
    model: str
    thinking: bool = False
    web_search: bool = False


@dataclass
class ModelInfo:
    id: str
    name: str
    provider: str


class ChatProvider(Protocol):
    name: str

    def list_models(self) -> list[ModelInfo]: ...

    def stream(self, req: ChatRequest) -> AsyncIterator[ChatEvent]: ...
