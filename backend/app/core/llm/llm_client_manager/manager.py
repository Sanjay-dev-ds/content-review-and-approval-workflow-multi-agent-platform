from functools import lru_cache
from langchain_core.language_models import BaseChatModel
from app.core.config.settings import settings


@lru_cache(maxsize=None)
def get_llm(provider: str | None = None, model: str | None = None) -> BaseChatModel:
    """Return a singleton LLM instance for the given provider/model pair."""
    _provider = provider or settings.DEFAULT_LLM_PROVIDER
    _model = model or settings.DEFAULT_MODEL

    if _provider == "anthropic":
        from langchain_anthropic import ChatAnthropic
        return ChatAnthropic(
            model=_model,
            api_key=settings.ANTHROPIC_API_KEY,
        )

    if _provider == "openai":
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(
            model=_model,
            api_key=settings.OPENAI_API_KEY,
        )

    raise ValueError(f"Unknown LLM provider: {_provider!r}")
