# mindful-dev

A **pre-action gate** for Claude Code (and interactive zsh): understand → reflect →
plan → verify → execute, with an auditable trail of everything the agent runs.

The goal is to replace "clobber and hope" with "understand, verify, execute" — and
to make that enforceable, not just aspirational, without getting in the way of
autonomous work.

## What's in here

| File | Role |
|---|---|
| `CLAUDE.md` | The charter — the five gates, tool-selection rules, security lens. Drop into a project (or `~/.claude/`) as agent memory. |
| `settings.json` | Reference Claude Code settings: `permissions.deny` hard blocks + the two hooks. **Merge selectively**, don't blind-copy. |
| `mindful_gate_hook.py` | `PreToolUse` (Bash) hook: logs every command and denies a tight catastrophic set. |
| `mindful_log_hook.py` | `PostToolUse` (Bash\|Write\|Edit) hook: records what actually ran. |
| `mindful_redact.py` | Shared best-effort secret redaction used by both hooks. |
| `mindful_gate.py` | Reusable Python `Gate()` context manager for gating your own scripts. |
| `env-guard.zsh` | Safe zsh defaults + a manual `mindful_gate` shell function. |
| `security.md`, `cloudflare-deploy.md` | Path-scoped operational rules (security scripts, Workers/Astro deploys). |

## Design decisions (the important part)

- **Hard blocking lives in `permissions.deny`** — declarative and engine-enforced.
  The `PreToolUse` hook is a *redundant backstop + logger*, not the primary control.
  (The version this repo started from emitted the wrong hook schema, so its blocks
  silently never fired — the classic "looks enforced, isn't". Fixed.)
- **Autonomous signed commits are never gated.** No `ask`/deny on `git commit`,
  `git push`, or ordinary work — gating those stalls background runs and defeats
  frictionless session recovery.
- **The pass path emits no decision.** A `PreToolUse` hook that returns
  `permissionDecision: "allow"` would bypass *every other* permission rule, so the
  hook stays silent unless it's denying.
- **Secrets are redacted before logging.** Commands can carry tokens; the trail
  must not. `mindful_redact.py` masks Bearer headers, `--token`/`key=` forms, and
  common provider prefixes. Best-effort — treat the trail as sensitive anyway.
- **`env-guard.zsh` is not auto-sourced.** Sourcing changes every future shell, so
  that's your deliberate call. `setopt nounset` is left **off** — it breaks most
  interactive prompt/completion frameworks.

## Install

Hooks:

```zsh
mkdir -p ~/.claude/hooks
cp mindful_gate_hook.py mindful_log_hook.py mindful_redact.py ~/.claude/hooks/
```

Then merge the `hooks` and `permissions` blocks from `settings.json` into your
existing `~/.claude/settings.json` (back it up first). A freshly-merged hook only
activates after you open `/hooks` once or restart Claude Code.

Charter: copy `CLAUDE.md` into a project root or `~/.claude/`.

Shell guard (optional, deliberate):

```zsh
mkdir -p ~/.config/mazze && cp env-guard.zsh ~/.config/mazze/
echo '[[ -f ~/.config/mazze/env-guard.zsh ]] && source ~/.config/mazze/env-guard.zsh' >> ~/.zshrc
```

## The gate-trail

Both hooks append JSONL to `~/.local/state/mindful-gate/gate-trail.jsonl`:

```json
{"timestamp":"…","phase":"PRE-EXECUTE","tool":"Bash","action":"…","passed":true,"source":"mindful_gate_hook"}
```

`PRE-EXECUTE` = about to run (from the gate hook); `POST-EXECUTE` = completed (from
the log hook). Inspect with `jq`. It's git-ignored and lives outside the repo.

## Verify

```zsh
python3 mindful_gate.py        # Gate() self-test
python3 mindful_redact.py      # redaction self-test
zsh -n env-guard.zsh           # shell syntax check
```
