---
paths:
  - "wrangler.toml"
  - "wrangler.jsonc"
  - "**/workers/**"
  - "**/cloudflare/**"
  - "**/*.worker.ts"
  - "**/astro.config.*"
---

# Cloudflare & Deployment Rules

- Always run `wrangler deploy --dry-run` before actual deploy
- Verify secrets are in wrangler secrets, not in code or wrangler.toml
- Check `wrangler tail` after deployment to verify no runtime errors
- Never commit `.dev.vars` or `.env` files
- Use `wrangler secret put` for all sensitive values
- Test locally with `wrangler dev` before deploying
- Confirm Cloudflare account ID and zone are correct before deploy
