# 5. Main flows, step by step

**Sources:** `docs/design/S-1.md`, `S-2.md`, `S-6.md`; `docs/backend-design.md` §5;
`docs/adr/0003-claim-before-charge-idempotent-payments.md`; `app/main.py`, `app/payments.py`.

## 5.1 A resident submits a maintenance request (S-1, AC-1)

```mermaid
sequenceDiagram
  actor R as Resident R1
  participant P as Page (data.js)
  participant A as API routes
  participant Au as auth.py
  participant Ac as access.py
  participant M as models.py
  participant D as PostgreSQL
  R->>P: category, description, Submit
  P->>A: POST /communities/{id}/requests (X-User-Id)
  A->>Au: current_user
  Au-->>A: user, or 401 "Unknown user"
  A->>Ac: require_resident(community)
  Ac-->>A: unit, or 404 "Not found"
  A->>M: RequestIn (trim, length, category)
  M-->>A: body, or 422 message
  A->>D: INSERT requests (status Open, created_at UTC)
  A-->>P: 201 RequestOut
  P->>A: GET /communities/{id}/requests
  A-->>P: 200 list, newest first
```

## 5.2 A manager moves a request forward (S-2, AC-7, AC-40)

```mermaid
sequenceDiagram
  actor M as Manager M1
  participant P as Page
  participant A as API
  participant D as PostgreSQL
  participant E as events.py
  M->>P: Start work
  P->>A: POST /requests/{id}/status {"status": "In progress"}
  A->>A: 401, then 404 unless manager of the request's community, then 422
  A->>D: BEGIN (READ COMMITTED); SELECT ... FOR UPDATE on the request
  alt unchanged, skips a step, or moves back
    A->>D: ROLLBACK
    A-->>P: 409 with the exact message
  else allowed move
    A->>D: UPDATE requests SET status
    A->>D: INSERT request_status_changes (append-only)
    A->>E: request_status_changed (S-12 hook)
    A->>D: COMMIT
    A-->>P: 200 ManagerRequestOut
  end
```

The resident's **reopen** follows the same shape: submitter only, `Resolved` only, and only within
`REOPEN_WINDOW_DAYS` of the latest resolve; afterwards the resident files a **follow-up**, a new
request linked by `related_request_id`.

## 5.3 The payment run: claim before charge (S-6, AC-19, AC-20, AC-22; ADR 0003)

```mermaid
sequenceDiagram
  participant S as POST /payment-runs (demo mode)
  participant Pay as payments.run_due_payments
  participant D as PostgreSQL
  participant X as Processor
  S->>D: db.payment_run_lock: pg_try_advisory_lock (one run at a time, INV-15)
  alt another run holds the lock
    S-->>S: 409 "Payment run already in progress"
  else
    S->>Pay: run(today)
    Pay->>D: finish Pending payments from an interrupted run first (AC-20)
    loop each schedule due today, current month only
      Pay->>D: skip if already Paid (INV-11)
      Pay->>D: lock the unit row, then INSERT payment Pending with a new idempotency key (claim)
      Pay->>X: charge(token, amount, key)
      X-->>Pay: paid or declined
      Pay->>D: UPDATE to Paid or Failed (never overwritten, INV-13)
    end
    Note over Pay,D: a declined charge is retried after RETRY_DELAY_DAYS, at most MAX_PAYMENT_ATTEMPTS
    Pay-->>S: counts
    S->>D: release the advisory lock (also on error)
  end
```

## 5.4 A manager records a manual payment (S-6 AC-21, D37)

```mermaid
sequenceDiagram
  actor M as Manager
  participant A as API
  participant D as PostgreSQL
  M->>A: POST /communities/{c}/units/{u}/manual-payments {"billing_month"}
  A->>A: 401; 404 unless manager of c and u is in c (INV-17); 422
  A->>D: lock the unit
  alt "Payment already recorded for this month", "Scheduled payment is pending" or "Dues are not set"
    A-->>M: 409 with the exact message (INV-12)
  else
    A->>D: INSERT payment Paid, method manual
    A-->>M: 201 PaymentOut
  end
```

## 5.5 The admin estate summary (S-19, AC-60 to AC-65; INV-77 to INV-82)

```mermaid
sequenceDiagram
  actor Ad as Admin
  participant P as Page (EstatePanel, Recharts)
  participant A as API
  participant Ac as access.py
  participant D as PostgreSQL
  Ad->>P: select an admin user
  P->>A: GET /admin/estate-summary (no body, no filters)
  A->>A: 401 "Unknown user" for an unknown caller
  A->>Ac: communities where the caller's role is exactly admin
  Ac-->>A: scope, or 404 "Not found" when there is none (INV-77)
  A->>A: as_of = clock.now(), whole seconds, UTC (D4)
  A->>D: one read-only snapshot: units, distinct residents, requests by status,<br/>active-request ages by ESTATE_REQUEST_AGE_BUCKET_DAYS,<br/>Paid amounts by billing_month (INV-78 to INV-81)
  A-->>P: 200 EstateSummaryOut {as_of, totals, communities, paid_by_month}
  P-->>Ad: summary cards, bar chart per community, line chart by month,<br/>table alternative, "Last updated" as_of
```

Board members, managers and residents get the same 404 as a caller with no admin membership
(S-6 OQ4 keeps board members away from payments). The response holds aggregates only: no tokens,
processor ids, idempotency keys or individual users (INV-82). For the demo,
`scripts/add_demo_admin.py` (`seed.provision_demo_admin`, demo mode and the fake processor only)
adds an `ADMIN` user who is admin of Mountain Ridge and Pine Hollow (S-19 D18 to D21, INV-83).
