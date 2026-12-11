"""Shared LLM factory.

Single source of truth for the model used across all agents. Swap the model
here once and every agent picks it up.

Provider is chosen by LLM_PROVIDER ("openai" or "gemini"). If it is not set,
OpenAI is used when OPENAI_API_KEY is present, otherwise Gemini. Gemini's free
tier (key from https://aistudio.google.com/apikey, no billing) is enough to
run the demo at zero cost.
"""

from __future__ import annotations

import os

from langchain_core.language_models.chat_models import BaseChatModel

DEFAULT_OPENAI_MODEL = "gpt-4o"
DEFAULT_GEMINI_MODEL = "gemini-3.5-flash-lite"

# Kept for backwards compatibility with code that imported it.
DEFAULT_MODEL = DEFAULT_OPENAI_MODEL


def _provider() -> str:
    explicit = os.getenv("LLM_PROVIDER", "").strip().lower()
    if explicit in {"openai", "gemini"}:
        return explicit
    return "openai" if os.getenv("OPENAI_API_KEY") else "gemini"


def get_llm(temperature: float = 0.0, model: str | None = None) -> BaseChatModel:
    if _provider() == "gemini":
        from langchain_google_genai import ChatGoogleGenerativeAI

        return ChatGoogleGenerativeAI(
            model=model or os.getenv("GEMINI_MODEL") or DEFAULT_GEMINI_MODEL,
            temperature=temperature,
            google_api_key=os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY"),
        )

    from langchain_openai import ChatOpenAI

    return ChatOpenAI(model=model or os.getenv("OPENAI_MODEL") or DEFAULT_OPENAI_MODEL, temperature=temperature)
