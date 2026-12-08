# ADR 0003: Save each attempt as Pending with an idempotency key before charging

**Status:** accepted (Milestone 2; S-6 D4, D26, D31, D35, AGENT-03 F-01 and F-11).

## Context

A double payment took three weeks to refund (E-9). The payment run can be interrupted after the
processor has charged a card but before the result is saved (S-6 §7, AC-20). A manual payment can
be recorded while the run is working on the same unit (AC-21, OQ5).

## Options

| Option | DI | PI | R | Notes |
|---|---|---|---|---|
| Charge first, then save the result | − a crash after the charge loses the record, and a restart charges again | 0 | 0 | The E-9 failure mode |
| **Save `Pending` with key `{unit}:{month}:{attempt}` under a unit-row lock, commit, then charge with that key; set `Paid`/`Failed` only if still `Pending`** | + a restart replays the same key; the processor returns the earlier result; the lock serializes manual payments | 0 | + deterministic, testable with `FakeProcessor` | Needs the processor to honor idempotency keys |
| Rely only on the processor's own deduplication | 0 depends on the provider | 0 | − hard to test locally | No local record of in-flight charges |

## Decision

Each attempt is saved as `Pending` with a unique idempotency key before the processor call (D4).
On restart, every `Pending` payment is charged again with its own key (D26). A completed payment
is never overwritten (D35, INV-13). The scheduled attempt and `record_manual_payment` lock the same
unit row and re-check the month in READ COMMITTED transactions (F-01, INV-9, INV-12).

**Decided by:** Sandeep Garg (architecture lead), as stated by Gustavo Abreu on 2026-12-07.

## Consequences

- **Easier:**
  - Exactly-once charging per unit and month survives a crash (AC-20).
  - Manual payments and runs cannot both succeed for a month (AC-21).
  - All of it is testable without a real processor.
- **Harder, and the later cost:**
  - Only one run may run at a time (D32). The final milestone adds an advisory lock for API runs
    only (INV-15).
  - A `FakeProcessor` keeps its stored results in memory, so a real process restart of the demo
    server cannot replay fake results (S-6 D38).
  - A real provider must support idempotency keys (D20, not built).
  - The duplicate-charge residual risk in D35 remains.
