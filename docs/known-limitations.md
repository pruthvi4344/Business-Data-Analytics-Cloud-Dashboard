# Known Limitations

- **No server-side JWT revocation.** Logout is audited but doesn't invalidate the access token
  itself — a captured token remains valid until it naturally expires (max 15 minutes by default).
  A production build should add a revocation list (e.g. Redis-backed `jti` blocklist).
- **Refresh token in `localStorage`.** The access token is memory-only, but the refresh token
  persists in `localStorage` for session continuity across reloads — an XSS vulnerability could
  exfiltrate it. The more defensible pattern is an httpOnly, Secure, SameSite cookie issued by the
  backend; that requires the frontend and backend to share a registrable domain or careful CORS
  configuration, which was out of scope for this build pass. See `docs/security.md`.
- **No rate limiting on `/auth/login`.** Nothing currently throttles repeated login attempts.
  Before this is internet-facing with real accounts, add rate limiting (API gateway, CloudFront,
  or an in-app limiter).
- **Self-service profile editing is admin-only.** There is no `PATCH /users/me` endpoint — only
  `ADMIN` can edit any user (including themselves) via `PATCH /users/{id}`. Analysts and managers
  see a read-only profile page. Adding a self-service endpoint would remove this asymmetry.
- **No pre-aggregated KPI cache.** Every KPI is computed on demand from live tables. The
  `kpi_snapshots` table exists in the schema for this purpose but nothing writes to it yet — fine
  at the current (seeded) data volume, but revisit before scaling to a much larger orders table.
- **AWS deployment is IaC-only, not applied.** `infra/terraform/` was written and reviewed but
  never run against a real AWS account in this session (no credentials were available) — see
  `docs/DEPLOYMENT.md` for the exact steps a future session should follow.
- **CI has not executed on GitHub.** `.github/workflows/ci.yml` mirrors exactly what was run
  locally in this session, but there is no GitHub remote configured yet, so it has not actually
  run in GitHub Actions.
- **Single ingestion format.** The validation engine understands one flat row shape (order line
  items referencing existing customers/products/regions by natural key). It does not ingest new
  customers/products/regions themselves — those are seed/admin-managed dimension data.
- **`npm audit` reports 7 advisories** (1 critical, 1 high, 5 moderate) as of this build. The
  critical (Vitest UI arbitrary file read) and high (Vite dev-server path traversal) findings are
  both in **devDependencies only** — they never ship in the production nginx image, which
  contains just the static `dist/` build output, and CI's `npm audit --omit=dev` gate does not
  see them. The one production-dependency advisory (`react-router-dom`, moderate: an open-redirect
  edge case) is below CI's `--audit-level=high` gate and was deliberately left unfixed this pass
  because the available fix is a v6→v7 major upgrade with breaking API changes that couldn't be
  safely made and fully re-verified within this session — see `docs/future-work.md`.
- **No email verification or password reset flow.** Accounts are created directly by an admin
  with a password set at creation time; there is no self-service signup or "forgot password" flow.
