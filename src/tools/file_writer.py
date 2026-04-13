"""Versioned file writer for code/output artifacts.

Writes to ./artifacts/<task_slug>/v<N>.py so demo runs leave a clean trail.
"""

from __future__ import annotations

import os
import re
from pathlib import Path

ARTIFACTS_DIR = Path("artifacts")


def _slugify(text: str, max_len: int = 40) -> str:
    s = re.sub(r"[^a-zA-Z0-9]+", "_", text.strip().lower()).strip("_")
    return s[:max_len] or "untitled"


def write_artifact(task: str, content: str, ext: str = "py") -> Path:
    """Save `content` under artifacts/<slug>/vN.<ext>. Returns the written path."""
    slug = _slugify(task)
    folder = ARTIFACTS_DIR / slug
    folder.mkdir(parents=True, exist_ok=True)
    existing = sorted(folder.glob(f"v*.{ext}"))
    next_n = len(existing) + 1
    path = folder / f"v{next_n}.{ext}"
    path.write_text(content, encoding="utf-8")
    return path
