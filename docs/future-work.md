# Future Work

- Apply the Terraform in `infra/terraform/` to a real AWS account and wire the CI `deploy-staging`
  / `smoke-test-staging` / `promote-production` jobs to it instead of their current placeholders.
- Move the refresh token from `localStorage` to an httpOnly cookie issued by the backend, and add
  a server-side revocation list for access tokens (see `docs/known-limitations.md`).
- Add a `PATCH /users/me` self-service endpoint so non-admin users can edit their own profile.
- Pre-aggregate KPIs into `kpi_snapshots` on a schedule (or right after each import) once the
  orders table is large enough that on-demand aggregation shows up in the p95 latency budget.
- Support ingesting new customers/products/regions through the same validation engine, not just
  order line items against existing dimension data.
- Add password reset / email verification and self-service signup.
- Expand the E2E suite (`e2e/tests/`) to cover the reports/export flow across all three roles and
  add visual regression coverage for the KPI charts.
- Upgrade `react-router-dom` to v7 and `vite`/`vitest` to their latest majors to clear the
  `npm audit` advisories noted in `docs/known-limitations.md`, re-testing the router migration
  carefully since v7 changes several APIs this app uses (`useNavigate`, `Location` typing).
- Wire a real alerting channel (e.g. CloudWatch Alarms → SNS → Slack) for repeated import
  failures or elevated API error rates, per spec §13.
