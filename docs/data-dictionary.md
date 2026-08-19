# Data Dictionary

All tables use a UUID primary key (`id`, generated client-side via `uuid4()`, PostgreSQL type
`UUID`) and, unless noted, `created_at`/`updated_at` timestamptz columns defaulted to `now()`.
Every table listed here is created and changed exclusively through Alembic migrations under
`backend/alembic/versions/` — there are no manual schema edits.

## customers

| Column | Type | Null? | Definition | Source | Allowed values | Validation | Example | PII |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| name | varchar(255) | no | Company/account name | seed / import header | free text | non-empty | "Berg, Beck and Mueller" | No (company name) |
| email | varchar(255) | yes | Primary contact address, also the import-time lookup key | seed / import | RFC-shaped email | matched against `EMAIL_RE` on import | contact@acme.example | **Yes** |
| segment | enum | no | `SMB` \| `MID_MARKET` \| `ENTERPRISE` | seed | fixed enum | must be one of the 3 values | `ENTERPRISE` | No |
| region_id | uuid FK→regions.id | no | Assigned sales region | seed | must exist in `regions` | FK constraint | — | No |
| is_active | bool | no | Whether the account is currently active | seed / admin | true/false | — | true | No |

Index/constraint rationale: `region_id` is indexed because every dashboard filter and the
`active_customer_count` KPI query join/filter on it.

## products

| Column | Type | Null? | Definition | Allowed values | Validation | Example |
| --- | --- | --- | --- | --- | --- | --- |
| sku | varchar(64), **unique** | no | Business key referenced by imports | free text, unique | must exist for a row to be accepted | `SKU-1000` |
| category | varchar(100) | no | Product grouping used in breakdowns | free text | — | `Analytics` |
| unit_price | numeric(12,2) | no | Current list price | ≥ 0 | — | 199.99 |
| is_active | bool | no | Whether it can still be sold | true/false | — | true |

## regions

| Column | Type | Null? | Definition |
| --- | --- | --- | --- |
| name | varchar(100), **unique** | no | Human-facing region name (`North America`, `EMEA`, `APAC`, `LATAM` in seed data) |

## orders (fact/header)

| Column | Type | Null? | Definition | Validation | Example |
| --- | --- | --- | --- | --- | --- |
| order_number | varchar(32), **unique** | no | Business key; also the duplicate-import boundary | must not already exist for a new import to be accepted | `ORD-000123` |
| customer_id | uuid FK→customers.id | no | Who placed the order | must resolve to an existing customer | — |
| region_id | uuid FK→regions.id | no | Denormalized from the customer at import time, so region-filtered KPI queries don't need a join to `customers` | must resolve to an existing region | — |
| order_date | date | no | Calendar date the order was placed | ≤ today, ≥ 2000-01-01 | 2026-01-15 |
| status | enum | no | `PENDING` \| `CONFIRMED` \| `SHIPPED` \| `DELIVERED` \| `CANCELLED` | one of the 5 values | `DELIVERED` |
| import_batch_id | uuid FK→import_batches.id, nullable | yes | Lineage: which import created this row (null for seed data) | — | — |

Index/constraint rationale: `order_number` unique + indexed (idempotency + lookup),
`customer_id`/`region_id`/`order_date` all indexed because every KPI query filters on at least
one of them.

## order_items (fact/detail)

| Column | Type | Null? | Definition | Validation |
| --- | --- | --- | --- | --- |
| order_id | uuid FK→orders.id | no | Parent order | `CASCADE` delete |
| product_id | uuid FK→products.id | no | Which product | must resolve to an existing product |
| quantity | integer | no | Units sold | `CHECK (quantity > 0)` |
| unit_price | numeric(12,2) | no | Price **at time of sale** (not the current `products.unit_price`) | `CHECK (unit_price >= 0)` |

## targets

| Column | Type | Null? | Definition | Validation |
| --- | --- | --- | --- | --- |
| region_id | uuid FK→regions.id | no | Which region the target applies to | `UNIQUE(region_id, period)` |
| period | date | no | First day of the target month | — |
| target_revenue | numeric(14,2) | no | Planned revenue for that region/month | ≥ 0 |

## users (security)

| Column | Type | Null? | Definition | PII |
| --- | --- | --- | --- | --- |
| email | varchar(255), **unique** | no | Login identifier | **Yes** |
| password_hash | varchar(255) | no | bcrypt hash (via passlib); plaintext is never stored or logged | **Yes** (sensitive) |
| full_name | varchar(255) | no | Display name | **Yes** |
| role | enum | no | `ADMIN` \| `ANALYST` \| `MANAGER` | No |
| is_active | bool | no | Deactivated users cannot authenticate | No |
| last_login_at | timestamptz, nullable | yes | Updated on every successful login | No |

## import_batches (source lineage)

| Column | Type | Null? | Definition | Validation |
| --- | --- | --- | --- | --- |
| source_filename | varchar(255) | no | Original uploaded filename | — |
| checksum | varchar(64), **unique** | no | SHA-256 of the raw file bytes | re-uploading an identical checksum returns `409 Conflict` |
| format | enum | no | `CSV` \| `JSON` | — |
| uploaded_by | uuid FK→users.id | no | Who ran the import | — |
| status | enum | no | `PENDING` \| `PROCESSING` \| `COMPLETED` \| `FAILED` | — |
| row_count | integer, nullable | yes | Number of data rows parsed from the file | — |

## validation_runs (data lineage) / validation_errors (quality evidence)

`validation_runs` carries the aggregate counters described in spec §05 (`total_records`,
`accepted_records`, `rejected_records`, `warning_count`, `duplicate_count`,
`missing_field_count`, `business_rule_failures`, `started_at`, `completed_at`). Each row in
`validation_errors` implements the exact contract from spec §05: `row_number`, `field`,
`rule_code`, `severity` (`CRITICAL` | `WARNING`), `message`, `raw_value`, `normalized_value`, all
scoped to a `validation_run_id`.

## audit_logs (governance)

| Column | Type | Null? | Definition |
| --- | --- | --- | --- |
| actor_user_id | uuid FK→users.id, nullable | yes | Null for pre-authentication events (e.g. `auth.login_failed` for an unknown email) |
| action | varchar(100) | no | Dot-namespaced event name, e.g. `user.role_changed`, `import.processed`, `auth.login_succeeded` |
| target_type / target_id | varchar(100) | yes | What the action was performed on |
| context | jsonb, nullable | yes | Structured before/after or summary details |

## kpi_snapshots (optional cache)

Not currently written by any code path — the schema exists per spec §04 for future use if KPI
computation needs to move from on-demand to pre-aggregated. `UNIQUE(metric, period, region_id)`
prevents duplicate snapshots for the same scope.
