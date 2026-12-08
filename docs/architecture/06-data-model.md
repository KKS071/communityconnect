# 6. Data model

**Sources:** `db/changelog/sql/001-baseline.sql`, `db/changelog/sql/002-sample-data-views.sql`,
`docs/backend-design.md` §1, `docs/sample-data.md`. The changelog is the single source of the
schema (ADR 0010); this page only draws it.

```mermaid
erDiagram
  communities ||--o{ units : has
  communities ||--o{ memberships : has
  users ||--o{ memberships : holds
  units |o--o{ memberships : "resident lives in"
  communities ||--o{ requests : has
  units ||--o{ requests : "raised for"
  users ||--o{ requests : submits
  requests |o--o{ requests : "follow-up of"
  requests ||--o{ request_status_changes : history
  users |o--o{ request_status_changes : "changed by"
  units ||--o| schedules : "has at most one"
  units ||--o{ payments : "billed"

  communities {
    BIGINT id PK
    TEXT name UK "1 to 100 chars"
    BIGINT dues_amount_cents "null until set"
  }
  units {
    BIGINT id PK
    BIGINT community_id FK
    TEXT label "unique per community"
  }
  users {
    BIGINT id PK
  }
  memberships {
    BIGINT user_id PK, FK
    BIGINT community_id PK, FK
    TEXT role "resident, board_member, manager, admin"
    BIGINT unit_id FK "residents only"
  }
  requests {
    BIGINT id PK
    BIGINT community_id FK
    BIGINT unit_id FK
    BIGINT submitted_by FK
    TEXT category
    TEXT description
    TEXT status "Open, In progress, Resolved"
    TEXT created_at "UTC"
    BIGINT related_request_id FK "follow-ups"
  }
  request_status_changes {
    BIGINT id PK
    BIGINT request_id FK
    TEXT from_status
    TEXT to_status "differs from from_status"
    BIGINT changed_by FK "null only for seed"
    TEXT changed_at "UTC"
  }
  schedules {
    BIGINT id PK
    BIGINT unit_id FK, UK
    TEXT method "ach, debit, credit"
    INTEGER day_of_month "1 to 28"
    TEXT token "never returned"
    BOOLEAN active
    TEXT created_at
  }
  payments {
    BIGINT id PK
    BIGINT unit_id FK
    TEXT billing_month "YYYY-MM"
    BIGINT amount_cents "more than 0"
    TEXT method "ach, debit, credit, manual"
    TEXT status "Pending, Paid, Failed"
    INTEGER attempt
    TEXT idempotency_key UK
    TEXT processor_id
    TEXT failed_on
    TEXT created_at
  }
```

**Database-enforced rules:** one `Paid` payment per unit and month (partial unique index
`payments_one_paid_per_unit_month`, INV-9); unique idempotency keys (INV-10); one schedule per
unit (INV-6); the CHECK constraints shown above.

## Read-only views for looking at the data (`002-sample-data-views.sql`)

| View | Shows | Leaves out |
|---|---|---|
| `v_people_and_roles` | Each person with community, role and unit (people without a membership included) | — |
| `v_requests_by_community` | Requests with community, unit, category, status, created and last-changed time | Description text and submitter |
| `v_payments_by_month` | Payments by community, unit and billing month, with method, status, amount and attempt | Schedule tokens (INV-8), idempotency keys, processor ids |

How to open them (Adminer or `psql`): `docs/sample-data.md`.
