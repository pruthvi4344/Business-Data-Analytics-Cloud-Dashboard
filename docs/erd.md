# Entity-Relationship Diagram

```mermaid
erDiagram
    REGIONS ||--o{ CUSTOMERS : "has"
    REGIONS ||--o{ ORDERS : "has"
    REGIONS ||--o{ TARGETS : "has"
    CUSTOMERS ||--o{ ORDERS : "places"
    PRODUCTS ||--o{ ORDER_ITEMS : "sold as"
    ORDERS ||--o{ ORDER_ITEMS : "contains"
    USERS ||--o{ IMPORT_BATCHES : "uploads"
    USERS ||--o{ AUDIT_LOGS : "acts as"
    IMPORT_BATCHES ||--o{ VALIDATION_RUNS : "produces"
    IMPORT_BATCHES ||--o{ ORDERS : "sourced"
    VALIDATION_RUNS ||--o{ VALIDATION_ERRORS : "contains"

    REGIONS {
        uuid id PK
        string name
    }
    CUSTOMERS {
        uuid id PK
        string name
        string email
        enum segment
        uuid region_id FK
        bool is_active
    }
    PRODUCTS {
        uuid id PK
        string sku
        string name
        string category
        numeric unit_price
        bool is_active
    }
    ORDERS {
        uuid id PK
        string order_number
        uuid customer_id FK
        uuid region_id FK
        date order_date
        enum status
        uuid import_batch_id FK
    }
    ORDER_ITEMS {
        uuid id PK
        uuid order_id FK
        uuid product_id FK
        int quantity
        numeric unit_price
    }
    TARGETS {
        uuid id PK
        uuid region_id FK
        date period
        numeric target_revenue
    }
    USERS {
        uuid id PK
        string email
        string password_hash
        string full_name
        enum role
        bool is_active
    }
    IMPORT_BATCHES {
        uuid id PK
        string source_filename
        string checksum
        enum format
        uuid uploaded_by FK
        enum status
        int row_count
    }
    VALIDATION_RUNS {
        uuid id PK
        uuid import_batch_id FK
        enum status
        int total_records
        int accepted_records
        int rejected_records
    }
    VALIDATION_ERRORS {
        uuid id PK
        uuid validation_run_id FK
        int row_number
        string field
        string rule_code
        enum severity
        string message
    }
    AUDIT_LOGS {
        uuid id PK
        uuid actor_user_id FK
        string action
        string target_type
        string target_id
        jsonb context
    }
    KPI_SNAPSHOTS {
        uuid id PK
        string metric
        date period
        uuid region_id FK
        numeric value
    }
```

## Key constraints

| Table | Constraint | Rationale |
| --- | --- | --- |
| `regions.name` | `UNIQUE` | region names are the human-facing dimension key |
| `customers.region_id` | `FK -> regions.id`, indexed | every customer belongs to exactly one region; region filter is a hot query path |
| `products.sku` | `UNIQUE`, indexed | SKU is the business key referenced by imports |
| `orders.order_number` | `UNIQUE`, indexed | business key; also the idempotency boundary for duplicate detection |
| `orders.customer_id`, `orders.region_id`, `orders.order_date` | indexed | all three are used directly by every KPI/analytics filter |
| `order_items.quantity` | `CHECK (quantity > 0)` | a zero/negative line item is not a valid sale |
| `order_items.unit_price` | `CHECK (unit_price >= 0)` | prevents negative revenue from bad data |
| `targets.(region_id, period)` | `UNIQUE` | one target per region per month, matching the target-attainment formula |
| `users.email` | `UNIQUE`, indexed | login lookup key |
| `import_batches.checksum` | `UNIQUE`, indexed | file-level idempotency — re-uploading identical bytes is rejected before validation runs |
| `validation_errors.validation_run_id` | indexed | every drill-down query filters by run |
| `audit_logs.actor_user_id`, `audit_logs.action`, `audit_logs.created_at` | indexed | audit queries filter/sort by all three |
