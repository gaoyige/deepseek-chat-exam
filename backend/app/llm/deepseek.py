"""DeepSeek implementation of ChatProvider.

DeepSeek's API is OpenAI-compatible and is called directly with httpx rather
than an SDK, because the web search tools are a non-standard tool type and the
request shape must stay under our control.
"""

import json
from collections.abc import AsyncIterator
from typing import Any, Iterable

import httpx

from app.llm.base import ChatEvent, ChatRequest, ModelInfo

MODELS: list[ModelInfo] = [
    ModelInfo(id="deepseek-flash", name="DeepSeek-V4.1-Flash", provider="deepseek"),
    ModelInfo(id="deepseek-v4-pro", name="DeepSeek-V4-Pro", provider="deepseek"),
]

WEB_SEARCH_TOOLS = [
    {"type": "deepseek_web_search"},
    {"type": "deepseek_read_url"},
]


def _search_events_from(holder: Any) -> list[ChatEvent]:
    """Pull citation and source links out of an annotations / server_tool_calls blob."""
    events: list[ChatEvent] = []
    if not isinstance(holder, dict):
        return events

    for ann in holder.get("annotations") or []:
        citation = (ann or {}).get("url_citation") or {}
        url = citation.get("url")
        if url:
            events.append(
                ChatEvent("search", {"url": url, "title": citation.get("title") or url})
            )

    for call in holder.get("server_tool_calls") or []:
        for inner in (call or {}).get("calls") or []:
            for source in (inner or {}).get("sources") or []:
                url = (source or {}).get("url")
                if url:
                    events.append(
                        ChatEvent(
                            "search", {"url": url, "title": source.get("title") or url}
                        )
                    )
            page = (inner or {}).get("page") or {}
            if page.get("url"):
                events.append(
                    ChatEvent(
                        "search",
                        {"url": page["url"], "title": page.get("title") or page["url"]},
                    )
                )
    return events


def events_from_chunk(obj: dict) -> list[ChatEvent]:
    """Translate one decoded SSE payload into zero or more ChatEvents."""
    events: list[ChatEvent] = []
    if not isinstance(obj, dict):
        return events

    events.extend(_search_events_from(obj))

    for choice in obj.get("choices") or []:
        if not isinstance(choice, dict):
            continue
        for holder in (choice.get("delta"), choice.get("message")):
            if not isinstance(holder, dict):
                continue
            reasoning = holder.get("reasoning_content")
            if reasoning:
                events.append(ChatEvent("reasoning", {"text": reasoning}))
            content = holder.get("content")
            if content:
                events.append(ChatEvent("content", {"text": content}))
            events.extend(_search_events_from(holder))
    return events


async def _aiter(lines: Iterable[str] | AsyncIterator[str]) -> AsyncIterator[str]:
    if hasattr(lines, "__aiter__"):
        async for line in lines:  # type: ignore[union-attr]
            yield line
    else:
        for line in lines:  # type: ignore[union-attr]
            yield line


async def parse_sse_lines(
    lines: Iterable[str] | AsyncIterator[str],
) -> AsyncIterator[ChatEvent]:
    """Turn raw `data: {...}` lines into ChatEvents. Emits `done` exactly once."""
    finished = False
    async for raw in _aiter(lines):
        if raw is None:
            continue
        line = raw.strip()
        if not line or not line.startswith("data:"):
            continue
        payload = line[5:].strip()
        if payload == "[DONE]":
            finished = True
            yield ChatEvent("done", {})
            return
        try:
            obj = json.loads(payload)
        except json.JSONDecodeError:
            continue
        for event in events_from_chunk(obj):
            yield event
    if not finished:
        yield ChatEvent("done", {})


class DeepSeekProvider:
    name = "deepseek"

    def __init__(self, api_key: str, base_url: str = "https://api.deepseek.com"):
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")

    def list_models(self) -> list[ModelInfo]:
        return list(MODELS)

    def build_payload(self, req: ChatRequest) -> dict:
        """Assemble the request body.

        Note: tool_choice and web_search_options must NOT be sent together with
        the deepseek_* tools - DeepSeek answers 400 if they are.
        """
        payload: dict[str, Any] = {
            "model": req.model,
            "messages": req.messages,
            "stream": True,
        }
        if req.thinking:
            payload["thinking"] = {"type": "enabled"}
        if req.web_search:
            payload["tools"] = list(WEB_SEARCH_TOOLS)
        return payload

    async def stream(self, req: ChatRequest) -> AsyncIterator[ChatEvent]:
        if not self.api_key:
            yield ChatEvent("error", {"message": "未配置 DEEPSEEK_API_KEY"})
            return

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "Accept": "text/event-stream",
        }
        payload = self.build_payload(req)

        try:
            timeout = httpx.Timeout(300.0, connect=30.0)
            async with httpx.AsyncClient(timeout=timeout) as client:
                async with client.stream(
                    "POST",
                    f"{self.base_url}/chat/completions",
                    headers=headers,
                    json=payload,
                ) as resp:
                    if resp.status_code != 200:
                        body = (await resp.aread()).decode("utf-8", "ignore")
                        yield ChatEvent(
                            "error",
                            {"message": f"DeepSeek 返回 {resp.status_code}: {body[:300]}"},
                        )
                        return
                    async for event in parse_sse_lines(resp.aiter_lines()):
                        yield event
        except Exception as exc:  # network failure must still end the stream
            yield ChatEvent("error", {"message": f"调用 DeepSeek 失败: {exc}"})
