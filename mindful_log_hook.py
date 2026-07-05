#!/usr/bin/env python3
"""
mindful_log_hook.py — Claude Code PostToolUse Hook

Logs every Bash/Write/Edit action after execution to gate-trail.jsonl.
Creates an auditable trail of all modifications.
"""

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

LOG_DIR = Path.home() / ".local" / "state" / "mindful-gate"
LOG_FILE = LOG_DIR / "gate-trail.jsonl"


def main():
    try:
        input_data = json.load(sys.stdin)
    except (json.JSONDecodeError, KeyError):
        return

    tool_name = input_data.get("tool_name", "unknown")
    tool_input = input_data.get("tool_input", {})
    tool_response = input_data.get("tool_response", {})

    # Extract relevant info based on tool type
    if tool_name == "Bash":
        action = tool_input.get("command", "")
    elif tool_name in ("Write", "Edit"):
        action = f"{tool_name}: {tool_input.get('file_path', 'unknown')}"
    else:
        action = f"{tool_name}: {json.dumps(tool_input)[:200]}"

    success = "error" not in str(tool_response).lower()

    LOG_DIR.mkdir(parents=True, exist_ok=True)
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "phase": "POST-EXECUTE",
        "action": action,
        "passed": success,
        "tool": tool_name,
        "source": "claude-code-posthook",
    }
    with open(LOG_FILE, "a") as f:
        f.write(json.dumps(entry) + "\n")


if __name__ == "__main__":
    main()
