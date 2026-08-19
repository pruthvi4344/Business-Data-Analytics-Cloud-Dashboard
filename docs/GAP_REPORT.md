# Final Audit — Gap Report

Per spec §15, this report never hides incomplete work. It reflects the state as of this build
session. **This is a draft written while Docker access was intermittently unavailable** — some
"verified" items below were confirmed earlier in the same session before an environment
interruption, and a few late-session frontend changes are marked pending re-verification rather
than assumed to still pass. Update this file the moment those checks are re-run.

## COMPLETED

- Full FastAPI backend: auth (JWT access+refresh), RBAC (`ADMIN`/`ANALYST`/`MANAGER`) on every
  protected route, user administration, 7-layer CSV/JSON validation engine, KPI service (7 KPIs
  with full lineage metadata), sales/customers/products read APIs with pagination/filtering,
  CSV report export, audit log with role-scoped visibility, health/readiness endpoints.
- All 12 warehouse tables modeled in SQLAlchemy with FK/unique/check constraints; first Alembic
  migration generated **against a real running Postgres** and applied successfully.
- Deterministic synthetic seed script (3 users, 4 regions, 60 customers, 30 products, 60 monthly
  targets, ~800 orders).
- Full React + TypeScript frontend: all 8 routes from spec §03, typed API client with silent
  token refresh, protected routes with role gating, command palette, demo-mode banner, the
  Metric Definition Drawer signature feature, URL-synced analytics filters, loading/empty/error
  states throughout.
- Backend test suite: unit (validation rules, KPI range math), repository/integration (DB
  constraints, KPI aggregation fixtures), API (auth, RBAC positive/negative, imports/validation
  end-to-end including duplicate/idempotency scenarios, KPIs, sales, users, reports).
- Frontend test suite written: format helpers, `Pagination`, `KpiCard` (including the drawer
  open/close flow), `ProtectedRoute` (role gating), `Login` page (success/failure/demo-fill).
- Playwright e2e suite written: auth flow, dashboard KPI drawer + drill-down navigation,
  analytics filtering, import upload (valid/invalid/duplicate), RBAC-driven nav visibility,
  report export download.
- CI workflow (`.github/workflows/ci.yml`) covering lint/typecheck/unit/integration/security-scan
  /image-build for both frontend and backend, with staging/production stages present as
  documented manual-gated placeholders.
- Docker Compose stack (db + backend + frontend) with health checks and a one-command
  reset/seed script.
- Terraform IaC for the full target AWS architecture (VPC, RDS, ECS Fargate + ALB, S3+CloudFront,
  Secrets Manager, Route 53/ACM) — written, not applied.
- Documentation: README, architecture diagram, ERD, data dictionary, KPI lineage, security
  write-up, deployment runbook, known limitations, future work.

## VERIFIED EVIDENCE

- **Backend, run against a disposable Postgres database in this session**: `pytest` — **75
  tests passing**, **83% statement coverage** (`--cov=app`); `ruff check .` — clean; `mypy app`
  — clean.
- **Manual API verification via curl against the running stack** (before the environment
  interruption): login issuing a valid JWT pair; KPI summary reconciling to a known fixture;
  pagination on `/sales`; RBAC returning 403 for an unauthorized role; a CSV import producing
  the exact expected accept/reject counts and rule codes; re-uploading an identical file
  returning `409`; uploading a file that reuses an existing `order_number` producing
  `DUPLICATE_ORDER_NUMBER`.
- **Alembic migration** was generated with `--autogenerate` against the real schema (not
  hand-written) and applied with `alembic upgrade head` with no errors, then reflected all 12
  tables and every index/constraint listed in `docs/erd.md`.
- **Docker builds**: both the backend dev image and the frontend dev image built successfully in
  this session.

## REMAINING GAPS (as of this draft)

- **Frontend build/typecheck/test run pending re-verification.** `npm run typecheck` and
  `npm run build` were run successfully once, but several files were edited afterward (an
  `apiRequest` body-typing bug, `KpiFilters`/`SalesFilters` index-signature errors, an unused
  import, and — found during a later accessibility review — five form `<label>`s across
  `Analytics.tsx`, `Reports.tsx`, and `AdminUsers.tsx` that weren't programmatically associated
  with their inputs via `htmlFor`/`id`, which would have silently broken both accessibility and
  the Playwright/RTL tests that select those fields by label). Those label fixes and the earlier
  TypeScript fixes have not yet been re-verified with a live `npm run build` / `npm run test` /
  `npm run lint` pass in this session — do that before treating the frontend as done.
- **Frontend test suite has never actually been executed.** The Vitest files
  (`format.test.ts`, `Pagination.test.tsx`, `KpiCard.test.tsx`, `ProtectedRoute.test.tsx`,
  `Login.test.tsx`) were written but not run — do that before reporting a frontend test count.
- **E2E suite has never been executed** against a live stack — `e2e/tests/*.spec.ts` are written
  but unverified. They also currently assume Playwright itself is installed
  (`cd e2e && npm install`), which has not been done.
- **`frontend/package-lock.json` does not exist yet.** `npm ci` in CI will fail until someone
  runs `npm install` once (ideally via the compose `dev` bind mount, so the lockfile lands on the
  host) and commits the result.
- **Performance experiment not executed.** `docs/benchmark.md` documents the method and workload
  script (`load-tests/kpi_summary_workload.js`) but has no recorded numbers yet — explicitly
  left as "pending" rather than fabricated.
- **AWS deployment not applied** — by explicit decision at the start of this build (no
  credentials available in this environment). `infra/terraform/` is unreviewed by `terraform
  validate`/`plan` since Terraform itself was never installed/run in this session.
- **CI has never executed on GitHub** — there is no git remote configured for this repository yet.
- **No live demo URL** — nothing has been deployed anywhere publicly accessible.
- **Resume claims**: only the backend numbers above (75 tests, 83% coverage) are currently
  measured. Do not add an endpoint count, KPI count, or any frontend/e2e number to a resume until
  each is re-derived from an actual passing run in this environment.

## Next steps to close these gaps

1. Restore Docker/shell access, then run in order: `npm run lint`, `npm run typecheck`,
   `npm run build`, `npm run test` in `frontend/`; fix anything that surfaces.
2. Run `npm install` once inside the frontend dev container (bind-mounted) to generate and
   commit `package-lock.json`.
3. Bring up the full `docker compose` stack, seed it, install Playwright in `e2e/`, and run the
   e2e suite against it; fix anything that surfaces.
4. Run the k6 workload twice (baseline vs. one indexing change) per `docs/benchmark.md`'s method
   and fill in the real numbers.
5. Re-run the full backend suite one final time to reconfirm the 75/83% figures still hold after
   all frontend-driven backend interactions above.
