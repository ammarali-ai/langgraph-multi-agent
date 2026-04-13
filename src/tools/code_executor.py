"""Subprocess-based Python code executor.

v1: free, fast-start, runs on the host. NOT safe for untrusted code from
public users — fine for single-user demos. Phase 5 will add a CodeExecutor
interface so we can swap in E2B without touching the Coder agent.
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile

DEFAULT_TIMEOUT = int(os.getenv("CODE_EXEC_TIMEOUT_SEC", "15"))


def run_python(code: str, timeout: int = DEFAULT_TIMEOUT) -> dict:
    """Run a Python snippet in a subprocess. Returns {stdout, stderr, returncode}."""
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False, encoding="utf-8") as f:
        f.write(code)
        path = f.name
    try:
        proc = subprocess.run(
            [sys.executable, path],
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        return {"stdout": proc.stdout, "stderr": proc.stderr, "returncode": proc.returncode}
    except subprocess.TimeoutExpired:
        return {"stdout": "", "stderr": f"timeout after {timeout}s", "returncode": -1}
    except Exception as e:
        return {"stdout": "", "stderr": f"executor error: {e}", "returncode": -1}
    finally:
        try:
            os.unlink(path)
        except OSError:
            pass
