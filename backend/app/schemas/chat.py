from pydantic import BaseModel, Field


class ChatBody(BaseModel):
    conversation_id: int
    content: str = Field(min_length=1)
    model: str = "deepseek-flash"
    thinking: bool = False
    web_search: bool = False


class ModelResponse(BaseModel):
    id: str
    name: str
    provider: str
