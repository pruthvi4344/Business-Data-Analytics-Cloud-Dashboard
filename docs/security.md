# Security

## Authentication & session handling

- Passwords are hashed with bcrypt via `passlib` (`app/core/security.py`); plaintext passwords are
  never persisted or logged.
- Auth uses JWTs (`python-jose`, HS256): a 15-minute access token and a 7-day refresh token
  (both configurable via `ACCESS_TOKEN_EXPIRE_MINUTES` / `REFRESH_TOKEN_EXPIRE_DAYS`). Tokens
  encode `sub` (user id), `role`, `type` (`access`/`refresh`), `iat`, `exp`, and a `jti`.
- **Frontend token storage**: the access token lives only in memory (a Zustand store, never
  written to `localStorage`), so it disappears on a hard refresh; the refresh token is kept in
  `localStorage` and used to silently re-establish a session on load. This is a pragmatic,
  documented simplification versus an httpOnly-cookie refresh flow — see *Known limitations* in
  the README — acceptable for a demo/portfolio deployment but the first thing to change before
  handling real customer data.
- `/auth/logout` records an audit event; token invalidation itself is expiry-based (no server-side
  revocation list) — see Known limitations.

## Authorization (RBAC)

- Every protected endpoint depends on `require_role(...)` or `get_current_user`
  (`app/core/deps.py`) — there is no route that touches the database without an explicit
  dependency, other than `/health` and `/ready`.
- Roles: `ADMIN`, `ANALYST`, `MANAGER`, enforced per the matrix in spec §07. Positive and negative
  cases are covered by `backend/tests/api/test_rbac.py` (e.g. only `ADMIN` can list/manage users,
  `MANAGER` cannot import data, `ANALYST` cannot view the audit log).
- Managers get a **restricted** view of `/audit` (only `import.*` actions) rather than the full
  governance trail, matching the "limited" cell in the RBAC matrix.

## Input validation & injection safety

- All database access goes through SQLAlchemy's Core/ORM query builder with bound parameters —
  no raw string-interpolated SQL anywhere in the codebase.
- Every request body is validated by a Pydantic schema; query parameters are typed (UUID, enum,
  date) so malformed input is rejected by FastAPI before it reaches application code.
- File uploads are size-capped (`MAX_UPLOAD_SIZE_MB`, default 10MB) and type-restricted to
  `.csv`/`.json` by extension, decoded strictly as UTF-8 (a non-UTF-8 file is rejected as a
  `FILE_ENCODING_INVALID` validation error rather than crashing the parser).

## CORS & transport

- `CORSMiddleware` is configured from `CORS_ORIGINS` (comma-separated); the example env only
  allows local dev origins. In production this must be set to the exact frontend origin(s) —
  never `*` alongside `allow_credentials=True`.
- HTTPS termination is expected at the load balancer / CloudFront in production (see
  `docs/DEPLOYMENT.md`); the app itself does not terminate TLS.

## Secrets

- No credentials are hardcoded anywhere in the codebase. Local dev secrets live in `.env`
  (gitignored); `.env.example` documents every variable with placeholder values only.
- In production, `docs/DEPLOYMENT.md` routes secrets through AWS Secrets Manager, injected as
  environment variables into the ECS task definition — never baked into the container image.

## Auditing

Per spec §07/§15, these actions are recorded to `audit_logs`: `auth.login_succeeded`,
`auth.login_failed`, `auth.logout`, `user.created`, `user.updated` (role/active-state changes),
`import.processed`, `import.rejected`. Each row is queryable via `GET /audit`.

## Dependency scanning

CI runs `pip-audit` against `backend/requirements.txt` and `npm audit` against the frontend
dependencies on every push (see `.github/workflows/ci.yml`).

## Known limitations (see README for the full list)

- No server-side JWT revocation list — a stolen access token remains valid until it expires
  (max 15 minutes) rather than being immediately killable.
- No rate limiting on `/auth/login` in this build — a production deployment should add one
  (e.g. at the API gateway/CloudFront layer) before it's internet-facing with real accounts.
