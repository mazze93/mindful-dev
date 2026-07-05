#!/usr/bin/env python3
"""
mindful_gate_hook.py — Claude Code PreToolUse Hook

Intercepts Bash tool calls before execution. Enforces:
1. No bash — zsh or python3 only
2. No destructive commands without prior gate declaration
3. Logs every command to gate-trail.jsonl

Reads the tool call JSON from stdin (Claude Code hook protocol).
Outputs JSON to allow or block the action.
"""

import json
import sys
import os
from datetime import datetime, timezone
from pathlib import Path

LOG_DIR = Path.home() / ".local" / "state" / "mindful-gate"
LOG_FILE = LOG_DIR / "gate-trail.jsonl"

# Commands that must never run
HARD_DENY = [
    "rm -rf /", "rm -rf ~", "rm -rf /*", "rm -rf ~/*",
    "mkfs", "dd if=", ":(){ :|:& };:",
    "curl * | sh", "curl * | bash", "wget * | sh", "wget * | bash",
    "chmod 777", "git push --force", "git push -f",
]

# Commands that require explicit gate verification
SOFT_DENY_PATTERNS = [
    "sudo ", "rm -rf", "git push", "git commit",
    "npm publish", "pip install", "brew install",
    "> /dev/sd", "mv /", "cp /",
]


def log_entry(phase: str, action: str, passed: bool, detail: str = ""):
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "phase": phase,
        "action": action,
        "passed": passed,
        "detail": detail,
        "source": "claude-code-hook",
    }
    with open(LOG_FILE, "a") as f:
        f.write(json.dumps(entry) + "\n")


def evaluate_command(cmd: str) -> dict:
    """Returns decision: allow, or deny with reason."""
    cmd_lower = cmd.lower().strip()

    # Gate 1: Hard deny — forbidden commands
    for pattern in HARD_DENY:
        if pattern in cmd_lower:
            log_entry("EXECUTE", cmd, False, f"Hard deny: matches {pattern}")
            return {
                "decision": "block",
                "reason": f"BLOCKED: Command matches forbidden pattern '{pattern}'. This command is never allowed under the Mindful Development protocol."
            }

    # Gate 2: Reject bash — enforce zsh or python3
    if cmd_lower.startswith("bash ") or cmd_lower == "bash":
        log_entry("PLAN", cmd, False, "bash forbidden — use zsh or python3")
        return {
            "decision": "block",
            "reason": "BLOCKED: bash is forbidden under Mindful Development protocol. Use zsh for shell operations or python3 for logic. bash lacks structured error handling and zsh parameter features."
        }

    # Gate 3: Soft deny — require user confirmation for risky commands
    for pattern in SOFT_DENY_PATTERNS:
        if pattern in cmd_lower:
            log_entry("VERIFY", cmd, False, f"Soft deny: matches {pattern}")
            return {
                "decision": "ask",
                "reason": f"CAUTION: Command '{cmd}' matches risky pattern '{pattern}'. Confirm: Have you verified assumptions? Is a rollback plan in place?"
            }

    # Gate 4: Allow with logging
    log_entry("EXECUTE", cmd, True, "Passed all gates")
    return {"decision": "allow"}


def main():
    try:
        input_data = json.load(sys.stdin)
    except (json.JSONDecodeError, KeyError):
        # If we can't parse, allow but log the failure
        log_entry("UNDERSTAND", "hook-input-parse-failed", False, "Could not parse hook input")
        print(json.dumps({"decision": "allow"}))
        return

    # Extract the command from the tool input
    tool_input = input_data.get("tool_input", {})
    command = tool_input.get("command", "")

    if not command:
        print(json.dumps({"decision": "allow"}))
        return

    result = evaluate_command(command)
    print(json.dumps(result))


if __name__ == "__main__":
    main()
