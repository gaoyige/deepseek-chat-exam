from datetime import datetime

from pydantic import BaseModel, Field


class ConversationResponse(BaseModel):
    id: int
    title: str
    model: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class CreateConversationRequest(BaseModel):
    title: str | None = None
    model: str = "deepseek-flash"


class RenameRequest(BaseModel):
    title: str = Field(min_length=1, max_length=255)


class MessageResponse(BaseModel):
    id: int
    role: str
    content: str
    reasoning_content: str | None = None
    model: str | None = None
    created_at: datetime

    model_config = {"from_attributes": True}
