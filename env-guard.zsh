#!/usr/bin/env zsh
# ~/.config/mazze/env-guard.zsh
# Sourced in .zshrc — sets safe defaults and provides mindful_gate()

# --- Environment Guard ---
export SHELL="/bin/zsh"
export LANG="${LANG:-en_US.UTF-8}"
export LC_ALL="${LC_ALL:-en_US.UTF-8}"

# Fail-fast on undefined variables (mindful: catch assumptions)
setopt nounset
# Don't clobber existing files with > (force explicit >!)
setopt noclobber
# Better globbing (zsh advantage over bash)
setopt extendedglob
setopt globstarshort

# --- Mindful Gate for shell operations ---
# Usage: mindful_gate "intent" [risk] && your_command
function mindful_gate() {
    local intent="${1:-}"
    local risk="${2:-low}"
    local ts=$(date -u +"%Y-%m-%dT%H:%M:%SZ")

    # Gate 1: Intent declared
    if [[ -z "$intent" ]]; then
        print -P "%F{red}FAIL%f: No intent declared. What are you about to do and why?" >&2
        return 1
    fi

    # Gate 2: Risk acknowledged
    case "$risk" in
        low|medium|high) ;;
        *)
            print -P "%F{red}FAIL%f: Risk must be low|medium|high" >&2
            return 1
            ;;
    esac

    # Gate 3: Interactive confirmation for medium/high risk
    if [[ "$risk" != "low" ]]; then
        print -P "%F{yellow}⚠ Risk=%f${risk}%F{yellow} — intent: %f${intent}" >&2
        print -P "%F{yellow}Verify: assumptions checked? rollback planned?%f" >&2
        read -q "REPLY?Proceed? (y/N) " || { print; return 1 }
        print
    fi

    # Log to gate trail
    local log_dir="${HOME}/.local/state/mindful-gate"
    mkdir -p "$log_dir"
    print -n "{"timestamp":"${ts}","phase":"EXECUTE","action":"${intent}","passed":true,"risk":"${risk}"}\n" >> "${log_dir}/gate-trail.jsonl"

    print -P "%F{green}✓ Gates passed%f: ${intent}"
}

# Alias to prevent accidental clobber (noglob for safety on rm)
alias rm='noclobber rm -i'
