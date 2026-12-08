# ADR 0009: Stripe in test mode as the payment processor, for card and ACH, with hosted UI

**Status:** DRAFT (proposed for team review). The chosen option is decided; the details marked
Proposed are not. Supersedes, once accepted, S-6 OQ1 and OQ2/D34 (see Consequences).

## Context

`StripeTestProcessor` is a placeholder that raises `ProcessorUnavailable` (S-6 D20;
`app/processor.py`). ACH is schedule-only (D34, OQ2) and residents pay no card fee (OQ1). NFR-3
(P0) requires a real processor for ACH and card with details captured only in the processor's
hosted form. CLAUDE.md authorizes no real payment processing.

## Options

| Option | DI | PI | R | Notes |
|---|---|---|---|---|
| Keep FakeProcessor; record payments manually | + no card data risk | − residents cannot pay | 0 | Fails NFR-3 |
| Another processor (e.g. a bank ACH file + a card gateway) | 0 | − two integrations | − | More PCI and NACHA work for the team |
| **Stripe, test mode only, PaymentIntents (card) and ACH Direct Debit via Financial Connections, Stripe-hosted UI, only tokens stored** | + idempotency keys match D4; SAQ-A-style scope (no PAN reaches us) | + one integration for both methods | + webhooks for delayed ACH outcomes and returns | Needs webhooks, an intent-id column and start-up key checks |

## Decision

**Decided by:** Gustavo Abreu (2026-12-08 choice): Stripe; test mode only for now; hosted
Checkout/Elements/Financial Connections; only processor tokens stored; ACH and card in v1; the card
fee is paid by the resident under DD-9 (credit only where state law allows, shown before confirm
and on the receipt, none on debit or ACH), behind settings OFF by default pending the legal check.

Proposed, owner: Team (details in `S-6-finish-NFR-3-stripe.md`):
- Start-up refuses `sk_live_`/`rk_live_`/`pk_live_` keys and any `livemode: true` object or event.
- D4 keys reused with an environment prefix; PaymentIntent id stored before confirm so a replay
  after Stripe's ~24 h key retention retrieves rather than re-creates.
- `POST /webhooks/stripe`, signature-verified, each event processed once; `Paid → Returned` for ACH
  returns with a per-community returned-payment fee (AC-34).
- `CARD_FEE_ENABLED`, `CARD_FEE_STATES`, `communities.card_fee_enabled`, all off/empty by default.
- ACH charging behind `ACH_CHARGING_ENABLED` until the team flips it (keeps
  `test_f04_...ach_schedules_are_not_charged` valid).
- New dependencies for approval: `stripe` (Python), `@stripe/stripe-js`, `@stripe/react-stripe-js`.

## Consequences

- **Easier:** NFR-3 met in test mode; AC-34, AC-37, AC-38 become buildable; no card or bank numbers
  touch the API.
- **Harder, and the later cost:**
  - S-6 OQ1, D2, OQ2, D20, D25, D34, D35, §5 and INV-13 must be amended before code.
  - Payment state now changes outside the run (webhooks), so the single-runner assumption (D32)
    no longer covers every writer; webhook writes must take the unit-row lock.
  - Going live is a separate decision: live keys, PCI SAQ, NACHA mandate wording, and the DD-9
    legal check per state.
  - Card surcharging stays off until the legal check; AC-38 wording conflicts with DD-9 on debit.
