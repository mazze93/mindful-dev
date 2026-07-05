# mindful-dev — Progress Log

> Session-recovery anchor. If a session is cut short, read this file top-to-bottom
> to see exactly where work stopped and what the next step is. Updated after every
> checkpoint, committed signed.

**Repo purpose:** The Mindful Development pre-action gate for Claude Code — a charter
(`CLAUDE.md`), enforcement config (`settings.json` fragment), PreToolUse/PostToolUse
hooks that log every action to a JSONL gate-trail, a reusable Python `Gate()` context
manager, and a zsh `env-guard` with safe shell defaults.

---

## Status: 🟡 in progress — Phase A (mindful-dev)

## Done
- [x] `git init` on `main`, scaffold (`.gitignore`, this file)
- [x] `mindful_gate_hook.py` — correct `permissionDecision` schema; tight regex backstop; no commit-gating; verified by pipe-test (5 catastrophic→deny, legit work→pass)
- [x] `mindful_log_hook.py` — robust structured success detection (no more false-flag on content containing "error")
- [x] `env-guard.zsh` — fixed malformed JSON log (now jq-built), `alias rm` bug, zsh parse issue; `nounset` left off by design; verified `zsh -n` + low-risk run

- [x] `mindful_gate.py` — self-test added; `python3 mindful_gate.py` → PASS
- [x] `CLAUDE.md` — macOS 27; clarified `bash`-as-language vs the Bash tool/runner
- [x] `mindful_redact.py` — NEW shared secret redactor; wired into both hooks; verified no leak in trail
- [x] canonical `settings.json` — targeted `permissions.deny` (not blanket `rm -rf *`), correct hook paths
- [x] `README.md`
- [x] `security.md`, `cloudflare-deploy.md` — reviewed, already sound (secret-in-log risk handled via redactor instead)

## Next
- [ ] Push mindful-dev: `gh repo create --private`
- [ ] **Phase B** — github-mcp-gateway (secrets-scan → init → improve → push)
- [ ] **Phase C** — global `~/.claude/settings.json` merge (backup + reversible, LAST)

## Design decisions (locked)
- Hard blocks live in `permissions.deny` (engine-enforced), NOT Python substring lists.
- The PreToolUse hook is a **logger** + a narrow, correctly-matched hard-deny backstop.
- Autonomous signed commits must never be gated — no `ask` on `git commit`/`git push`.
- `env-guard.zsh` is authored here but NOT auto-sourced into `~/.zshrc` (that changes every shell).

## Deferred / open questions for Mazze
- `setopt nounset` in an interactive shell breaks many prompt/completion frameworks — left OFF by default; opt in deliberately.
- Global `~/.claude/settings.json` merge is a separate final phase (backup + reversible).
