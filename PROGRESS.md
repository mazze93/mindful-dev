# mindful-dev — Progress Log

> Session-recovery anchor. If a session is cut short, read this file top-to-bottom
> to see exactly where work stopped and what the next step is. Updated after every
> checkpoint, committed signed.

**Repo purpose:** The Mindful Development pre-action gate for Claude Code — a charter
(`CLAUDE.md`), enforcement config (`settings.json` fragment), PreToolUse/PostToolUse
hooks that log every action to a JSONL gate-trail, a reusable Python `Gate()` context
manager, and a zsh `env-guard` with safe shell defaults.

---

## Status: 🟡 in progress

## Done
- [x] `git init` on `main`, scaffold (`.gitignore`, this file)

## Next
- [ ] Fix `mindful_gate_hook.py`: correct PreToolUse schema (`hookSpecificOutput.permissionDecision`),
      strip dead `HARD_DENY`/`SOFT_DENY` substring lists, keep a tight correctly-matched
      hard-deny + full logging. **No commit/push gating.**
- [ ] Improve `mindful_log_hook.py` (robust success detection)
- [ ] Improve `mindful_gate.py` (the reusable `Gate()` context manager)
- [ ] Fix `env-guard.zsh` (broken JSON log line; `alias rm='noclobber rm -i'` bug; flag `nounset`)
- [ ] Fix `CLAUDE.md` (macOS 27.0 not "Tahoe 26.5"; reconcile "bash FORBIDDEN" with tool reality)
- [ ] Tighten `security.md`, `cloudflare-deploy.md`
- [ ] Correct the canonical `settings.json` (mindful-dev copy)
- [ ] `README.md`
- [ ] Push: `gh repo create --private`

## Design decisions (locked)
- Hard blocks live in `permissions.deny` (engine-enforced), NOT Python substring lists.
- The PreToolUse hook is a **logger** + a narrow, correctly-matched hard-deny backstop.
- Autonomous signed commits must never be gated — no `ask` on `git commit`/`git push`.
- `env-guard.zsh` is authored here but NOT auto-sourced into `~/.zshrc` (that changes every shell).

## Deferred / open questions for Mazze
- `setopt nounset` in an interactive shell breaks many prompt/completion frameworks — left OFF by default; opt in deliberately.
- Global `~/.claude/settings.json` merge is a separate final phase (backup + reversible).
