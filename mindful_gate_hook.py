#!/usr/bin/env python3
"""
mindful_gate_hook.py — Claude Code PreToolUse hook (matcher: Bash)

Two jobs, in order:
  1. Log every Bash command to the gate-trail BEFORE it runs (audit trail).
  2. Deny a *tight, precisely-matched* set of catastrophic commands as a
     defense-in-depth backstop behind the declarative `permissions.deny` rules
     in settings.json.

Design decisions (see repo PROGRESS.md / CLAUDE.md):
  - Hard blocking is owned by `permissions.deny` (engine-enforced, declarative).
    This hook is a redundant backstop + logger, NOT the primary control.
  - It NEVER gates ordinary work — no `git commit`, `git push`, `sudo`, or
    `pip install` prompts. Gating those would stall autonomous/background runs.
  - On the pass path it prints NOTHING and exits 0, so the normal permission
    flow (allow/ask/deny rules, user prompts) still applies. Emitting an
    "allow" decision here would short-circuit every other permission rule — a
    footgun we deliberately avoid.
  - Matching is regex with real boundaries, not `substring in cmd`. The old
    version tested `"curl * | sh" in cmd` — a literal that never matches.

Hook protocol: reads the tool-call JSON on stdin; to DENY, prints
  {"hookSpecificOutput": {"hookEventName": "PreToolUse",
                          "permissionDecision": "deny",
                          "permissionDecisionReason": "..."}}
Any parse/logic failure fails OPEN (prints nothing, exits 0) so a broken hook
can never wedge the session — auditability is best-effort, safety is delegated
to permissions.deny.
"""

import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

LOG_DIR = Path.home() / ".local" / "state" / "mindful-gate"
LOG_FILE = LOG_DIR / "gate-trail.jsonl"

# Redact secrets before they reach the trail. Import the sibling module (both
# hooks live in the same dir); degrade to identity if unavailable.
sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    from mindful_redact import redact
except Exception:
    def redact(text: str) -> str:
        return text

# Catastrophic, effectively-never-legitimate commands. Kept deliberately small
# and precise; `permissions.deny` is the primary, broader gate.
CATASTROPHIC = [
    # rm -rf targeting / ~ /* ~/* $HOME (flags in any order, e.g. -rf, -fr, -r -f)
    (re.compile(r"\brm\b(?=[^|;&]*\s-[a-z]*r)(?=[^|;&]*\s-[a-z]*f)"
                r"[^|;&]*\s(/|~|\$HOME)(\s|/|\*|$)"),
     "recursive-force delete of a root/home path"),
    # classic fork bomb
    (re.compile(r":\(\)\s*\{\s*:\s*\|\s*:\s*&\s*\}\s*;\s*:"), "fork bomb"),
    # filesystem creation
    (re.compile(r"\bmkfs(\.\w+)?\b"), "mkfs (format filesystem)"),
    # raw disk write
    (re.compile(r"\bdd\b[^|;&]*\bof=/dev/"), "dd writing to a raw device"),
    # pipe-to-shell installers
    (re.compile(r"\b(curl|wget)\b[^|]*\|\s*(sudo\s+)?(sh|bash|zsh)\b"),
     "pipe network content straight into a shell"),
    # world-writable on a system root
    (re.compile(r"\bchmod\b[^|;&]*\b777\b[^|;&]*\s/(?:\s|$|etc|usr|bin|var)"),
     "chmod 777 on a system path"),
]


def log(action: str, passed: bool, detail: str = "") -> None:
    """Best-effort append to the gate-trail. Never raises."""
    try:
        LOG_DIR.mkdir(parents=True, exist_ok=True)
        with open(LOG_FILE, "a") as f:
            f.write(json.dumps({
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "phase": "PRE-EXECUTE",
                "tool": "Bash",
                "action": redact(action),
                "passed": passed,
                "detail": detail,
                "source": "mindful_gate_hook",
            }) + "\n")
    except Exception:
        pass  # auditing is best-effort; never wedge the session


def deny(reason: str) -> None:
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": reason,
        }
    }))


def main() -> None:
    try:
        data = json.load(sys.stdin)
        command = (data.get("tool_input") or {}).get("command", "")
    except Exception:
        return  # fail open

    if not command:
        return

    for pattern, why in CATASTROPHIC:
        if pattern.search(command):
            log(command, passed=False, detail=f"catastrophic: {why}")
            deny(f"BLOCKED by mindful-dev backstop: {why}. "
                 f"If this is genuinely intended, run it yourself outside the agent.")
            return

    # Pass path: record it, emit no decision, let normal permission flow run.
    log(command, passed=True, detail="logged; deferred to permission rules")


if __name__ == "__main__":
    main()
