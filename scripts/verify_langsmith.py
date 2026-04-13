"""One-shot LangSmith tracing verification.

Usage:
    python scripts/verify_langsmith.py

Loads .env, makes one traced GPT-4o call, prints the run URL.
If LANGCHAIN_TRACING_V2=true and LANGCHAIN_API_KEY is set, the call will
appear in your LangSmith project within seconds.
"""

from __future__ import annotations

import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage


def main() -> None:
    load_dotenv()

    required = ["OPENAI_API_KEY", "LANGCHAIN_API_KEY"]
    missing = [k for k in required if not os.getenv(k)]
    if missing:
        raise SystemExit(f"Missing env vars: {missing}. Copy .env.example → .env and fill them in.")

    if os.getenv("LANGCHAIN_TRACING_V2", "").lower() != "true":
        print("WARNING: LANGCHAIN_TRACING_V2 is not 'true' — call will not be traced.")

    print(f"LangSmith project: {os.getenv('LANGCHAIN_PROJECT', 'default')}")

    llm = ChatOpenAI(model="gpt-4o", temperature=0)
    resp = llm.invoke([HumanMessage(content="Reply with exactly: pong")])
    print(f"LLM response: {resp.content!r}")
    print("Check LangSmith dashboard for the trace.")


if __name__ == "__main__":
    main()
