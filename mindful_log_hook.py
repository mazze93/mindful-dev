#!/usr/bin/env python3
"""
mindful_log_hook.py — Claude Code PostToolUse hook (matcher: Bash|Write|Edit)

Appends an auditable record of every completed action to the gate-trail. This is
the "what actually happened" half of the trail; mindful_gate_hook.py records the
"what was about to happen" half.

Fails silently and never blocks — auditing is best-effort by design.
"""

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

LOG_DIR = Path.home() / ".local" / "state" / "mindful-gate"
LOG_FILE = LOG_DIR / "gate-trail.jsonl"

sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    from mindful_redact import redact
except Exception:
    def redact(text: str) -> str:
        return text


def describe(tool_name: str, tool_input: dict) -> str:
    """Human-readable one-liner for the action, per tool type."""
    if tool_name == "Bash":
        return tool_input.get("command", "")
    if tool_name in ("Write", "Edit"):
        return f"{tool_name}: {tool_input.get('file_path', 'unknown')}"
    return f"{tool_name}: {json.dumps(tool_input)[:200]}"


def succeeded(tool_response) -> bool:
    """
    Robust success detection. The old version did
    `"error" not in str(tool_response).lower()`, which false-flags any file
    whose *content* contains the word "error". Instead, inspect structure:
    trust explicit success/error signals, and only fall back to a string scan
    when there is no structured signal at all.
    """
    if isinstance(tool_response, dict):
        # Explicit boolean signals win.
        for key in ("success", "is_error", "isError", "error"):
            if key in tool_response:
                val = tool_response[key]
                if key == "success":
                    return bool(val)
                # is_error / error present and truthy => failure
                return not bool(val)
        return True  # a structured response with no error signal = success
    if tool_response in (None, "", []):
        return True
    # Unstructured fallback: a leading "error" token is a reasonable signal.
    return not str(tool_response).lstrip().lower().startswith("error")


def main() -> None:
    try:
        data = json.load(sys.stdin)
    except Exception:
        return

    tool_name = data.get("tool_name", "unknown")
    tool_input = data.get("tool_input") or {}
    tool_response = data.get("tool_response")

    try:
        LOG_DIR.mkdir(parents=True, exist_ok=True)
        with open(LOG_FILE, "a") as f:
            f.write(json.dumps({
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "phase": "POST-EXECUTE",
                "tool": tool_name,
                "action": redact(describe(tool_name, tool_input)),
                "passed": succeeded(tool_response),
                "source": "mindful_log_hook",
            }) + "\n")
    except Exception:
        pass


if __name__ == "__main__":
    main()
