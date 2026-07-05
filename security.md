---
paths:
  - "**/*.sh"
  - "**/*.zsh"
  - "**/security/**"
  - "**/audit/**"
  - "**/truststore/**"
  - "**/hardening/**"
---

# Security Operations Rules

- Always run security scripts in dry-run mode first
- Never auto-delete certificates, keys, or truststore entries — rename with .noncompliant suffix
- Log all security operations to JSON with timestamp, action, and result
- Use `openssl` for certificate inspection, not ad-hoc parsing
- Verify file permissions after any security modification (chmod should be explicit, never 777)
- Include rollback instructions in every security script output
- Tag output with risk level: [LOW] [MEDIUM] [HIGH]
