#!/usr/bin/env python3
"""
mindful_gate.py — Pre-Action Gate Protocol

Enforces the Mindful Development charter before any execution:
  1. UNDERSTAND  — restate the problem, flag what you know vs assume
  2. REFLECT     — check context/memories for prior patterns
  3. PLAN        — choose the right tool (Python for logic, zsh for system ops)
  4. VERIFY      — confirm approach holds, identify edge cases
  5. EXECUTE     — only now run code, with rollback plan declared

Usage:
    from mindful_gate import Gate

    with Gate(
        intent="Audit truststore for expired certificates",
        assumptions=[
            ("Keychain API accessible", True),
            ("System truststore at default path", True),
            ("No network required", False),
        ],
        tool="python",
        rationale="Security framework bindings + structured error handling",
        risk="low",
        rollback="Restore from Time Machine; certs are renamed not deleted",
        context_ref="2025-11 truststore audit workflow",
    ) as g:
        g.verify("assumptions checked against current system state")
        g.verify("tool choice justified — needs CFDataRef introspection")
        g.verify("no destructive ops without dry-run")
        # --- actual execution starts here ---
        g.execute(lambda: do_audit())
"""

import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from dataclasses import dataclass, field
from typing import Callable, List, Tuple, Optional


@dataclass
class Assumption:
    statement: str
    verified: bool = False
    note: str = ""


@dataclass
class GateLog:
    timestamp: str
    phase: str
    action: str
    passed: bool
    detail: str = ""


class GateError(Exception):
    """Raised when a pre-action gate fails."""
    pass


class Gate:
    """
    Pre-action gate context manager. Enforces mindful execution protocol.

    All gates must pass before the `execute()` block runs.
    Decision trail is logged to JSON for inspection.
    """

    LOG_DIR = Path.home() / ".local" / "state" / "mindful-gate"
    LOG_FILE = LOG_DIR / "gate-trail.jsonl"

    def __init__(
        self,
        intent: str,
        assumptions: List[Tuple[str, bool]] | None = None,
        tool: str = "python",
        rationale: str = "",
        risk: str = "low",
        rollback: str = "",
        context_ref: str = "",
        log: bool = True,
    ):
        if not intent.strip():
            raise GateError("Gate 1 (UNDERSTAND): intent must be declared")

        self.intent = intent
        self.assumptions = [
            Assumption(statement=s, verified=v)
            for s, v in (assumptions or [])
        ]
        self.tool = tool.lower().strip()
        self.rationale = rationale
        self.risk = risk.lower()
        self.rollback = rollback
        self.context_ref = context_ref
        self._log: List[GateLog] = []
        self._should_log = log
        self._verifications: List[str] = []

        if self.risk not in ("low", "medium", "high"):
            raise GateError(f"Risk must be low|medium|high, got: {self.risk}")

        self._log_entry("UNDERSTAND", f"Intent: {intent}", True)
        self._log_entry(
            "UNDERSTAND",
            f"Assumptions declared: {len(self.assumptions)}",
            True,
        )
        if context_ref:
            self._log_entry(
                "REFLECT",
                f"Context referenced: {context_ref}",
                True,
            )

    def _log_entry(
        self, phase: str, action: str, passed: bool, detail: str = ""
    ):
        entry = GateLog(
            timestamp=datetime.now(timezone.utc).isoformat(),
            phase=phase,
            action=action,
            passed=passed,
            detail=detail,
        )
        self._log.append(entry)

    def verify(self, check: str):
        """Gate 4 (VERIFY): register a verification check."""
        self._verifications.append(check)
        self._log_entry("VERIFY", check, True)

    def _all_gates_pass(self) -> bool:
        unverified = [a for a in self.assumptions if not a.verified]
        if unverified:
            stmts = "; ".join(a.statement for a in unverified)
            self._log_entry(
                "VERIFY",
                f"Unverified assumptions: {stmts}",
                False,
            )
            return False

        if self.tool == "bash":
            self._log_entry(
                "PLAN",
                "Tool=bash — consider Python or zsh instead",
                False,
                "bash lacks structured error handling and zsh parameter features",
            )
            return False

        if not self.rationale.strip():
            self._log_entry(
                "PLAN",
                "No rationale for tool choice",
                False,
            )
            return False

        if self.risk in ("medium", "high") and not self.rollback.strip():
            self._log_entry(
                "VERIFY",
                f"Risk={self.risk} but no rollback plan declared",
                False,
            )
            return False

        return True

    def execute(self, fn: Callable):
        """Gate 5 (EXECUTE): run the function only if all gates pass."""
        if not self._all_gates_pass():
            self._flush_log()
            raise GateError(
                "Pre-action gates failed — review gate-trail.jsonl"
            )

        self._log_entry(
            "EXECUTE",
            f"Running: {self.intent} (tool={self.tool}, risk={self.risk})",
            True,
        )
        self._flush_log()
        return fn()

    def _flush_log(self):
        if not self._should_log:
            return
        self.LOG_DIR.mkdir(parents=True, exist_ok=True)
        with open(self.LOG_FILE, "a") as f:
            for entry in self._log:
                f.write(json.dumps({
                    "timestamp": entry.timestamp,
                    "phase": entry.phase,
                    "action": entry.action,
                    "passed": entry.passed,
                    "detail": entry.detail,
                    "intent": self.intent,
                    "tool": self.tool,
                    "risk": self.risk,
                }) + "\n")

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is not None:
            self._log_entry(
                "EXECUTE",
                f"Exception: {exc_type.__name__}: {exc_val}",
                False,
            )
            self._flush_log()
        return False


def _selftest() -> int:
    """Smoke test: a passing gate runs its fn; a failing gate raises GateError."""
    failures = 0

    # 1. All gates satisfied -> execute() returns the fn's result.
    with Gate(
        intent="selftest: passing gate",
        assumptions=[("dependency verified", True)],
        tool="python",
        rationale="pure logic, no side effects",
        risk="low",
        log=False,
    ) as g:
        g.verify("no destructive ops")
        result = g.execute(lambda: 42)
    if result != 42:
        print(f"FAIL: expected 42, got {result}"); failures += 1
    else:
        print("ok: passing gate executed")

    # 2. Unverified assumption -> execute() must raise.
    try:
        with Gate(
            intent="selftest: unverified assumption",
            assumptions=[("path exists", False)],
            tool="python",
            rationale="x",
            log=False,
        ) as g:
            g.execute(lambda: "should not run")
        print("FAIL: unverified assumption did not block"); failures += 1
    except GateError:
        print("ok: unverified assumption blocked")

    # 3. medium risk without rollback -> must raise.
    try:
        with Gate(
            intent="selftest: risky, no rollback",
            tool="zsh",
            rationale="x",
            risk="medium",
            log=False,
        ) as g:
            g.execute(lambda: "nope")
        print("FAIL: medium risk without rollback did not block"); failures += 1
    except GateError:
        print("ok: medium risk without rollback blocked")

    # 4. tool=bash (any case) -> must raise.
    try:
        with Gate(intent="selftest: bash", tool="BASH",
                  rationale="x", log=False) as g:
            g.execute(lambda: "nope")
        print("FAIL: tool=bash did not block"); failures += 1
    except GateError:
        print("ok: tool=bash blocked")

    print("PASS" if failures == 0 else f"{failures} FAILURE(S)")
    return failures


if __name__ == "__main__":
    sys.exit(1 if _selftest() else 0)
