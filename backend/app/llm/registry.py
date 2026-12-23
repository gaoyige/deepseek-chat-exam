"""Provider registry.

To plug in another vendor: implement ChatProvider, add one entry below, and its
models show up in GET /api/models and in the frontend dropdown automatically.
"""

from app.core.config import get_settings
from app.llm.base import ChatProvider, ModelInfo
from app.llm.deepseek import DeepSeekProvider

_settings = get_settings()

PROVIDERS: dict[str, ChatProvider] = {
    "deepseek": DeepSeekProvider(
        api_key=_settings.deepseek_api_key,
        base_url=_settings.deepseek_base_url,
    ),
}

DEFAULT_PROVIDER = "deepseek"


def get_provider(name: str = DEFAULT_PROVIDER) -> ChatProvider:
    if name not in PROVIDERS:
        raise KeyError(f"未注册的模型供应商: {name}")
    return PROVIDERS[name]


def get_provider_for_model(model_id: str) -> ChatProvider:
    """Find the provider that owns model_id, falling back to the default."""
    for provider in PROVIDERS.values():
        if any(m.id == model_id for m in provider.list_models()):
            return provider
    return get_provider(DEFAULT_PROVIDER)


def list_all_models() -> list[ModelInfo]:
    models: list[ModelInfo] = []
    for provider in PROVIDERS.values():
        models.extend(provider.list_models())
    return models
