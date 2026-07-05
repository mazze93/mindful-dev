#!/usr/bin/env python3
"""
mindful_redact.py — best-effort secret redaction for the gate-trail.

The gate hooks log full commands. A command can carry a token (Bearer headers,
--token flags, provider key prefixes). The Mindful Development charter says never
log credentials, so both hooks pass the action through redact() first.

Best-effort, not a guarantee: it catches common shapes. Treat the gate-trail as
sensitive regardless (it lives under ~/.local/state, git-ignored).
"""

import re

_PLACEHOLDER = "«redacted»"

_PATTERNS = [
    # Authorization: Bearer <token>  (also inside -H "...")
    re.compile(r"(?i)(authorization:\s*bearer\s+)\S+"),
    re.compile(r"(?i)(authorization:\s*basic\s+)\S+"),
    # key=value / key: value for sensitive-looking keys
    re.compile(r"(?i)\b((?:api[_-]?key|access[_-]?key|secret[_-]?key|"
               r"token|password|passwd|secret|client[_-]?secret)\s*[=:]\s*)"
               r"'?\"?[^\s'\"]+"),
    # --token <v> / --password=<v> style flags
    re.compile(r"(?i)(--(?:token|password|secret|api[_-]?key|access[_-]?key)"
               r"(?:[=\s]+))'?\"?[^\s'\"]+"),
    # provider token prefixes (GitHub, OpenAI, Slack, AWS, Google, Stripe)
    re.compile(r"\b(gh[oprsu]_|github_pat_|sk-|xox[baprs]-|AKIA|AIza|"
               r"sk_live_|rk_live_)[A-Za-z0-9_\-]{6,}"),
]


def redact(text: str) -> str:
    if not text:
        return text
    out = text
    for pat in _PATTERNS:
        if pat.groups:
            out = pat.sub(lambda m: m.group(1) + _PLACEHOLDER, out)
        else:
            out = pat.sub(_PLACEHOLDER, out)
    return out


if __name__ == "__main__":
    samples = [
        'curl -H "Authorization: Bearer gho_abcdef1234567890" https://api',
        "wrangler secret put X --token=sk-verysecretvalue",
        "git remote add o https://ghp_deadbeefcafe123456@github.com/x/y",
        "echo API_KEY=AIzaSyD-verysecret_value_here",
        "ls -la  # no secrets here",
    ]
    ok = True
    for s in samples:
        r = redact(s)
        leaked = any(tok in r for tok in
                     ("gho_abcdef", "sk-verysecret", "ghp_deadbeef", "AIzaSyD-verysecret"))
        print(("LEAK " if leaked else "ok   ") + r)
        ok = ok and not leaked
    print("PASS" if ok else "FAIL")
    raise SystemExit(0 if ok else 1)
