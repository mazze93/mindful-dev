#!/usr/bin/env zsh
# env-guard.zsh — safe shell defaults + a manual mindful_gate() for interactive use.
#
# INSTALL: source it from ~/.zshrc, e.g.
#     [[ -f ~/.config/mazze/env-guard.zsh ]] && source ~/.config/mazze/env-guard.zsh
# It is intentionally NOT auto-sourced by this repo — sourcing changes every
# future shell, so that's a deliberate choice you make, not a side effect.

# --- Environment ---
export LANG="${LANG:-en_US.UTF-8}"
export LC_ALL="${LC_ALL:-en_US.UTF-8}"

# Don't silently clobber files with `>` — require explicit `>!` to overwrite.
setopt noclobber
# zsh globbing niceties (advantages over bash).
setopt extendedglob
setopt globstarshort

# NOTE: `setopt nounset` (error on unset variables) is intentionally NOT enabled.
# It reads well as "catch assumptions", but in an interactive shell it breaks
# most prompt/completion frameworks (p10k, zsh-autosuggestions, etc.), which
# legitimately reference unset parameters. Enable it per-script if you want it:
#     emulate -L zsh; setopt nounset   # inside a function/script, scoped safely

# --- Mindful gate for interactive shell operations ---
# Usage: mindful_gate "intent" [low|medium|high] && your_command
# Declares intent, forces confirmation on medium/high risk, and appends a
# structured line to the gate-trail. Returns non-zero to short-circuit the &&.
function mindful_gate() {
    local intent="${1:-}"
    local risk="${2:-low}"
    local ts
    ts="$(date -u +%Y-%m-%dT%H:%M:%SZ)"

    if [[ -z "$intent" ]]; then
        print -P "%F{red}FAIL%f: no intent declared — what are you about to do, and why?" >&2
        return 1
    fi

    case "$risk" in
        low|medium|high) ;;
        *) print -P "%F{red}FAIL%f: risk must be low|medium|high" >&2; return 1 ;;
    esac

    if [[ "$risk" != "low" ]]; then
        print -P "%F{yellow}⚠ risk=%f${risk}%F{yellow} — intent:%f ${intent}" >&2
        print -P "%F{yellow}Verify: assumptions checked? rollback planned?%f" >&2
        if ! read -q "?Proceed? (y/N) "; then
            print
            return 1
        fi
        print
    fi

    local log_dir="${HOME}/.local/state/mindful-gate"
    mkdir -p "$log_dir"
    # Build the JSON with jq so intents containing quotes/backslashes stay valid.
    if command -v jq >/dev/null 2>&1; then
        jq -nc --arg ts "$ts" --arg intent "$intent" --arg risk "$risk" \
            '{timestamp:$ts, phase:"EXECUTE", action:$intent, passed:true, risk:$risk, source:"env-guard"}' \
            >> "${log_dir}/gate-trail.jsonl"
    else
        # Fallback: escape backslashes and double quotes for a minimal safe line.
        local esc="${intent//\\/\\\\}"; esc="${esc//\"/\\\"}"
        printf '{"timestamp":"%s","phase":"EXECUTE","action":"%s","passed":true,"risk":"%s","source":"env-guard"}\n' \
            "$ts" "$esc" "$risk" >> "${log_dir}/gate-trail.jsonl"
    fi

    print -P "%F{green}✓ gates passed%f: ${intent}"
}

# Interactive safety: prompt before deleting. (`rm` stays `rm`; this only adds -i.)
alias rm='rm -i'
