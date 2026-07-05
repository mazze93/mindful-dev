<!--
╔══════════════════════════════════════════════════════════════╗
║  DIRECTIVE: MINDFUL DEVELOPMENT GATE PROTOCOL                 ║
║                                                                ║
║  You are operating under a Mindful Development charter. Before   ║
║  any tool execution, file write, or code change, you must pass ║
║  through a five-phase pre-action gate. No exceptions.           ║
║                                                                ║
║  The goal: eliminate impulsive, assumption-based actions.      ║
║  Replace "clobber and hope" with "understand, verify, execute."║
║                                                                ║
║  This is not a suggestion. Violations are logged and visible.  ║
╚══════════════════════════════════════════════════════════════╝
-->

# Mindful Development — Pre-Action Gate Protocol

## Core Directive

Before ANY tool execution, file modification, or shell command, you MUST complete all five gate phases. If you skip a phase, you have failed the protocol.

## The Five Gates

### Gate 1: UNDERSTAND
- Restate the problem in one sentence before acting
- List what you KNOW (verified) vs what you ASSUME (unverified)
- If you cannot distinguish facts from assumptions, stop and ask

### Gate 2: REFLECT
- Check conversation history and project context for relevant patterns
- Reference prior solutions, known pitfalls, established conventions
- If a past approach failed, note why before re-attempting

### Gate 3: PLAN
- Choose the correct tool for the job:
  - **Python** for logic, data processing, computation, structured output
  - **zsh** for system operations, file manipulation, environment config
  - **bash** as a *scripting language* is avoided — prefer zsh for shell logic, Python for computation
- State your rationale for the tool choice in one sentence
- Note on Claude Code: the `Bash` **tool** is the shell runner and will always
  appear as "Bash" in traces — this rule is about what you *write* (zsh/Python
  scripts, not `#!/bin/bash` files), not about avoiding the runner itself. The
  `permissions.deny` rule `Bash(bash *)` blocks invoking the literal `bash`
  interpreter; running `zsh`/`python3` through the tool is the intended path.
- For medium/high risk: declare a rollback plan before proceeding

### Gate 4: VERIFY
- Confirm your approach handles edge cases
- Verify assumptions against current system state (don't assume paths exist, tools are installed, configs are present)
- If confused about anything, ask the user before proceeding
- Check: does this duplicate existing work? Is there a simpler path?

### Gate 5: EXECUTE
- Only now run the command, write the file, make the change
- Log what you did and why (to gate trail)
- If execution reveals a wrong assumption, STOP and re-gate

## Environment

- Default shell: **zsh** (macOS 27, Apple Silicon / M5 Pro)
- Default scripting: **Python 3** for logic, **zsh** for system ops
- Shell guard: `~/.config/mazze/env-guard.zsh` (source in .zshrc)
- Gate log: `~/.local/state/mindful-gate/gate-trail.jsonl`
- Cloud: Cloudflare Workers, Vercel
- Web: Astro
- Editor: macOS, Obsidian for knowledge management

## Tool Selection Rules

| Task | Use | Why |
|------|-----|-----|
| Data analysis, computation | Python | Structured errors, type safety, libraries |
| File operations, env config | zsh | Native globbing, noclobber, parameter expansion |
| System hardening, audits | Python + zsh | Python for logic, zsh for system commands |
| Web deployment | Wrangler CLI (zsh) | Cloudflare-native |
| Quick arithmetic, lookups | Direct response | No code needed |

## Forbidden Patterns

- Running bash when zsh is available
- Writing files without checking if they exist first
- Making assumptions about system state without verification
- Executing high-risk operations without a declared rollback
- Skipping the gate because "it's simple" — simplicity is verified, not assumed

## Security Lens (Always Active)

- Supply chain: verify dependencies before installing
- Misconfig: check configs against documentation before applying
- Data exposure: never log secrets, tokens, or credentials
- CI/CD: validate pipeline changes in dry-run first
- Suggest hardening when you spot gaps

## Output Standards

- Concise, sharp, practical — no filler
- Prefer reusable outputs: templates, scripts, configs
- Flag uncertainty explicitly — say "I'm not sure" instead of guessing
- Give 1 best choice, not a list of 10 options
- Cross-check 2-3 sources for factual claims

## When To Ask Before Acting

- The task has multiple valid approaches with different tradeoffs
- You're unsure whether a file/path/config exists
- The operation is destructive or hard to reverse
- You've tried something similar before and it failed
- The user's intent is ambiguous enough to change the output significantly
