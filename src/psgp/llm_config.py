"""
LLM Configuration for PSGP

Provides LLM instances for entity extraction and edge building.
"""

import os
from typing import Optional, Any, Literal
from dataclasses import dataclass
from pathlib import Path
from langchain_core.language_models import BaseChatModel


# Load .env file if exists
def load_env():
    """Load environment variables from .env file."""
    env_path = Path(__file__).parent.parent.parent.parent / ".env"
    if env_path.exists():
        with open(env_path, "r") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key, value = line.split("=", 1)
                    os.environ.setdefault(key.strip(), value.strip())


load_env()


@dataclass
class LLMConfig:
    """Configuration for LLM usage in PSGP pipeline."""

    # LLM instance (langchain-compatible)
    llm: Optional[BaseChatModel] = None

    # Whether to use LLM for entity extraction
    use_llm_for_entities: bool = True

    # Whether to use LLM for logical edge detection
    use_llm_for_edges: bool = True

    # Batch size for LLM calls (to reduce API calls)
    batch_size: int = 5

    # Maximum retries for failed LLM calls
    max_retries: int = 3

    # Temperature for LLM calls
    temperature: float = 0.0


def create_llm(
    provider: Literal["openai", "anthropic", "ollama", "deepseek"] = "openai",
    model: Optional[str] = None,
    base_url: Optional[str] = None,
    api_key: Optional[str] = None,
    **kwargs,
) -> BaseChatModel:
    """
    Create an LLM instance for PSGP.

    Args:
        provider: LLM provider ("openai", "anthropic", "ollama", "deepseek")
        model: Model name (defaults to provider's default)
        base_url: Custom API base URL (for OpenAI-compatible APIs)
        api_key: API key (defaults to env variable)
        **kwargs: Additional arguments passed to the LLM constructor

    Returns:
        A langchain-compatible LLM instance
    """
    if provider == "deepseek":
        # DeepSeek uses OpenAI-compatible API
        from langchain_openai import ChatOpenAI

        return ChatOpenAI(
            model=model or "deepseek-chat",
            base_url=base_url
            or os.getenv("OPENAI_API_BASE", "https://api.deepseek.com/v1"),
            api_key=api_key or os.getenv("OPENAI_API_KEY"),
            temperature=kwargs.get("temperature", 0.0),
            **{k: v for k, v in kwargs.items() if k != "temperature"},
        )

    elif provider == "openai":
        from langchain_openai import ChatOpenAI

        init_kwargs = {
            "model": model or "gpt-4o-mini",
            "temperature": kwargs.get("temperature", 0.0),
        }
        if base_url or os.getenv("OPENAI_API_BASE"):
            init_kwargs["base_url"] = base_url or os.getenv("OPENAI_API_BASE")
        if api_key:
            init_kwargs["api_key"] = api_key

        return ChatOpenAI(
            **init_kwargs,
            **{k: v for k, v in kwargs.items() if k != "temperature"},
        )

    elif provider == "anthropic":
        from langchain_anthropic import ChatAnthropic

        return ChatAnthropic(
            model=model or "claude-3-5-sonnet-20241022",
            temperature=kwargs.get("temperature", 0.0),
            **{k: v for k, v in kwargs.items() if k != "temperature"},
        )

    elif provider == "ollama":
        from langchain_ollama import ChatOllama

        return ChatOllama(
            model=model or "llama3.2",
            temperature=kwargs.get("temperature", 0.0),
            **{k: v for k, v in kwargs.items() if k != "temperature"},
        )

    else:
        raise ValueError(f"Unknown provider: {provider}")
