"""Shared LLM factory.

Single source of truth for the model used across all agents. Swap the model
name here once and every agent picks it up.
"""

from __future__ import annotations

from langchain_openai import ChatOpenAI

DEFAULT_MODEL = "gpt-4o"


def get_llm(temperature: float = 0.0, model: str = DEFAULT_MODEL) -> ChatOpenAI:
    return ChatOpenAI(model=model, temperature=temperature)
