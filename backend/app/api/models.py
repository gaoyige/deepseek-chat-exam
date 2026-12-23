from fastapi import APIRouter, Depends

from app.core.security import get_current_user
from app.db.models import User
from app.llm.registry import list_all_models
from app.schemas.chat import ModelResponse

router = APIRouter(prefix="/api/models", tags=["models"])


@router.get("", response_model=list[ModelResponse])
async def get_models(current_user: User = Depends(get_current_user)):
    """Models come from the provider registry, never a hardcoded frontend list."""
    return [
        ModelResponse(id=m.id, name=m.name, provider=m.provider)
        for m in list_all_models()
    ]
