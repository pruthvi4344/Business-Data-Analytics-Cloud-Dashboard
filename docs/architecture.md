# Architecture

## System overview

```mermaid
flowchart LR
    subgraph Client
        FE[React + TypeScript SPA]
    end

    subgraph API["FastAPI backend"]
        MW[Request-context middleware\n+ CORS + exception handlers]
        R1[Auth / RBAC router]
        R2[Imports router]
        R3[Validation router]
        R4[KPI router]
        R5[Sales / Customers / Products routers]
        R6[Reports / Audit routers]
        SVC[Service layer]
        REPO[Repository layer]
    end

    DB[(PostgreSQL\nwarehouse)]

    FE -- "JSON over HTTPS, JWT bearer" --> MW
    MW --> R1 & R2 & R3 & R4 & R5 & R6
    R1 & R2 & R3 & R4 & R5 & R6 --> SVC
    SVC --> REPO
    REPO --> DB
```

## Data lifecycle (spec §04)

```mermaid
flowchart LR
    A[Source file\nCSV/JSON] --> B[Ingestion\nPOST /imports]
    B --> C[Staging\nin-memory parsed rows]
    C --> D[Schema validation\ncolumn/type/format]
    D --> E[Business validation\nrow + domain rules]
    E --> F[Referential + duplicate\n+ cross-record checks]
    F --> G{Accepted?}
    G -- yes --> H[Warehouse\norders / order_items]
    G -- no --> I[validation_errors\n+ rejected count]
    H --> J[KPI service\non-demand aggregation]
    I --> K[Data Quality Center UI]
    J --> L[Dashboard / Analytics UI]
```

## Backend layers

| Layer | Location | Responsibility |
| --- | --- | --- |
| Routers | `app/api/routers/*.py` | HTTP concerns only: path/query parsing, status codes, calling services |
| Schemas | `app/schemas/*.py` | Pydantic request/response contracts |
| Services | `app/services/*.py` | Business logic, transaction boundaries, orchestration |
| Repositories | `app/repositories/*.py` | SQL query construction, no business logic |
| Validation engine | `app/validation/*.py` | Pure functions: parsing + per-row rule checks |
| Models | `app/models/*.py` | SQLAlchemy ORM mappings, one file per table |
| Core | `app/core/*.py` | Config, security (JWT/hashing), logging, exceptions, DI |

## Frontend structure

| Directory | Contents |
| --- | --- |
| `src/api/` | Typed fetch client (`client.ts`) + one function per endpoint group (`endpoints.ts`) |
| `src/store/` | Zustand auth store (access token in memory, refresh token in `localStorage`) |
| `src/pages/` | One component per route from spec §03 |
| `src/components/` | Shared UI: `Layout`, `ProtectedRoute`, `KpiCard`, `MetricDefinitionDrawer`, `CommandPalette`, table/empty/error/skeleton states |
| `src/lib/` | Formatting helpers, the TanStack Query client |

## Request/response conventions

- Every error response follows `{ "error": { "code", "message", "details", "request_id" } }`
  (see `app/core/exceptions.py`), and every response carries an `x-request-id` header set by
  `RequestContextMiddleware`, which also injects that ID into every structured log line.
- Every protected route depends on `require_role(...)` or `get_current_user` from `app/core/deps.py`
  — there is no endpoint that reads from the database without an explicit auth dependency except
  `/health` and `/ready`.
