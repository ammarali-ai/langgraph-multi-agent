"""Tests for src/tools/* — fully offline."""

from __future__ import annotations

import os
import pytest

from src.tools.file_writer import write_artifact, _slugify
from src.tools.search import tavily_search
from src.tools.code_executor import run_python


# ---------- file writer ----------

def test_slugify_basic():
    assert _slugify("Hello, World!") == "hello_world"
    assert _slugify("  spaces   here ") == "spaces_here"
    assert _slugify("") == "untitled"


def test_write_artifact_versions(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    p1 = write_artifact("demo task", "print(1)")
    p2 = write_artifact("demo task", "print(2)")
    assert p1.name == "v1.py"
    assert p2.name == "v2.py"
    assert p1.read_text() == "print(1)"


# ---------- code executor ----------

def test_executor_timeout():
    result = run_python("import time; time.sleep(60)", timeout=1)
    assert result["returncode"] == -1
    assert "timeout" in result["stderr"]


# ---------- tavily search graceful fallback ----------

@pytest.mark.asyncio
async def test_tavily_returns_empty_without_key(monkeypatch):
    monkeypatch.delenv("TAVILY_API_KEY", raising=False)
    result = await tavily_search("anything")
    assert result == []
