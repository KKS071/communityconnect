# S-6 finish and NFR-3: Stripe test-mode processor, ACH and card, returns, card fee, balance

**Status:** DRAFT prepared by Claude Code for human review. Nothing here is implemented. No real
payment processing is authorized (CLAUDE.md): **Stripe test mode only**.

**Decided by Gustavo Abreu (2026-12-08):** Stripe; test mode only for now; the processor's hosted
UI (Checkout / Elements / Financial Connections for ACH); only processor tokens stored; ACH and
card in v1; the card fee is paid by the resident (DD-9: credit cards only where state law allows,
shown before confirming and on the receipt, no fee on debit or ACH). DD-9 is "Needs legal check",
so the fee ships behind settings that are **OFF by default**. Everything else: "Proposed, owner: ...".

**Traces to:** NFR-3, S-6 finish, S-14/AC-34, S-17/AC-37, S-18/AC-38, DD-9; S-6 D2, D4, D16, D20,
D25, D26, D29, D31, D34, D35, OQ1, OQ2; INV-7 to INV-13. ADR draft:
`adr-0009-stripe-test-mode-processor.md`.

## 0. Design-doc amendments that must come first (API contract rule)

| Item | Today | Change required by the 2026-12-08 decision |
|---|---|---|
| S-6 OQ1, D2, §3 non-goal "no card fees" | association absorbs card fees; charge = dues exactly | resident pays the card fee where allowed (S-18); charge = dues + fee; fee 0 when the feature is off, so AC-19 (`amount_cents == dues`) still holds by default |
| S-6 OQ2, D34, §2, R4, D25 | ACH is schedule-only, never charged | ACH is charged by the run and settled by webhook (§3.2) |
| S-6 D20 | "processor_id null while Pending" | the PaymentIntent id is stored as soon as it exists (§4) |
| S-6 D35 / INV-13 | a completed Payment is never overwritten | add one transition: `Paid → Returned` for ACH, by webhook only (§3.3) |
| S-6 §5 Payment.status | `Pending`, `Paid`, `Failed` | + `Returned` |

**Existing test impact:** `tests/test_s6_payments.py::test_f04_community_without_dues_and_ach_schedules_are_not_charged`
pins D34 (ACH not charged). Proposed, owner: Team: gate ACH charging behind `ACH_CHARGING_ENABLED`
(default off) so that test, and every locked test, keeps passing unchanged; a human then decides
whether to change that test's expected value when the default flips. No locked acceptance or API
test asserts ACH non-charging.

## 1. Test mode only

- Keys from environment only: `STRIPE_TEST_KEY` (secret, already named in D20),
  `STRIPE_PUBLISHABLE_KEY`, `STRIPE_WEBHOOK_SECRET`. Never in the repo, `.env.example` holds placeholders.
- **Start-up refuses** (process exits) when `PROCESSOR = stripe_test` and: the secret key is
  missing, starts with `sk_live_` or `rk_live_`, or does not start with `sk_test_`/`rk_test_`; the
  publishable key starts with `pk_live_`; or the webhook secret is missing. Checked in
  `processor.configure_from_settings()` (which already raises on a bad PROCESSOR).
- Defence in depth: every Stripe response object carries `livemode`; a `livemode: true` object or
  webhook event raises and stops the run (D31) / returns 400. Proposed, owner: Team.
- A restricted key (`rk_test_`) limited to PaymentIntents, SetupIntents, Customers,
  PaymentMethods and Financial Connections is preferred. Proposed, owner: Team.

## 2. Saving a payment method (hosted UI; NFR-3: no account or card number reaches the API)

1. New endpoint `POST /communities/{cid}/payment-setup {method}` (resident of a unit, INV-3):
   creates or reuses a Stripe Customer for the unit's resident and a **SetupIntent**
   (`usage=off_session`; `payment_method_types=["card"]` for `debit`/`credit`,
   `["us_bank_account"]` with Financial Connections verification for `ach`). Returns only
   `{client_secret, publishable_key}`.
2. The page mounts Stripe Elements (Payment Element) or Financial Connections with that client
   secret; card or bank details go from the browser to Stripe only.
3. The page then calls the existing `POST /communities/{cid}/payment-schedules` with
   `token = <SetupIntent id>`. In Stripe mode the server retrieves the SetupIntent and requires
   `status = succeeded`, `customer` = the unit's customer, `livemode = false`, and a method type
   matching `method`; otherwise `422 "Payment method not verified"` (new message, Proposed).
   It stores the resulting `pm_...` id and the `cus_...` id (§4), never the SetupIntent secret.
4. **Debit vs credit** is taken from Stripe (`card.funding`), not from the resident's choice. A
   mismatch with `method` is refused with `422 "Card type does not match"`. Proposed, owner: Team
   (alternative: store `funding` and derive `method`). `prepaid`/`unknown` funding: treat as
   debit (no fee). Proposed, owner: Sandeep Garg.
- Hosted **Checkout** (setup mode) is an acceptable alternative to Elements for step 2; Elements
  keeps the user on `/app/`. Proposed, owner: Team.
- `FakeProcessor` and the opaque test tokens stay for tests (D29); the token check in step 3
  applies only when `PROCESSOR = stripe_test`.

## 3. Charging

### 3.1 `StripeTestProcessor.charge(token, amount_cents, idempotency_key)` (card)

Keeps the `Processor` protocol and `ChargeResult` (D28). Proposed implementation:
- `PaymentIntent.create(amount, currency="usd", customer, payment_method, off_session=True,
  confirm=True, metadata={payment_id, unit_id, billing_month, attempt, env},
  idempotency_key=f"{STRIPE_IDEMPOTENCY_PREFIX}:{idempotency_key}")`.
  The D4 key `{unit}:{month}:{attempt}` is reused unchanged; the prefix (environment + schema)
  stops two environments sharing one Stripe test account from colliding (S-6 §8 risk P-01, P-02).
- Result mapping (D20, D16, D31):

| Stripe outcome | Result |
|---|---|
| `status = succeeded` | `succeeded` → Paid |
| `CardError` (incl. `card_declined`), or `requires_payment_method` | `declined` → Failed (D17 retry applies) |
| `requires_action` (off-session authentication needed) | `declined` → Failed; resident notified to pay on-session. Proposed, owner: Team |
| `APIConnectionError`, `RateLimitError`, HTTP 5xx, timeout | raise `ProcessorUnavailable` → stays Pending, retried with the same key next run (D16, D26) |
| `processing` (card; rare) | new `pending` result → stays Pending; settled by webhook. Proposed |
| `AuthenticationError`, `InvalidRequestError`, `livemode` true, unknown status | raise (not `ProcessorUnavailable`) → run stops (D31) |

- **Idempotency key expiry (risk):** Stripe keeps idempotency keys about 24 h. A D26 replay days
  later with the same key would create a *second* PaymentIntent. Mitigation, Proposed, owner:
  Team: create the PaymentIntent unconfirmed, store its id in `payments.processor_intent_id` in
  its own commit, then confirm it; a replay with a stored intent id **retrieves** (and if needed
  confirms) that intent instead of creating one. This amends D20 (§0) and is INV-75.

### 3.2 ACH Direct Debit (`us_bank_account`)

- Same call with the saved bank PaymentMethod. Stripe returns `processing`; the processor returns
  the new `pending` result, the Payment stays **Pending** with `processor_intent_id` set, and the
  run counts it in a new `RunResult.submitted` field. Proposed, owner: Team (adding a field
  changes `RunResultOut`; alternative: count it in `skipped`, D16).
- Settlement arrives by webhook only (§5): `payment_intent.succeeded` → Paid;
  `payment_intent.payment_failed` → Failed (with `failed_on` = event date, so D17 retry applies).
- OQ2 asked whether ACH should show Paid before the 3–5 business day return window (E-10). Stripe
  sends `succeeded` after its own settlement delay, which reduces but does not remove late
  returns; S-14 handles the rest. The amended OQ2 must say this.
- D26 replay for an ACH Payment with a stored intent id only retrieves its status; it never
  re-confirms a `processing` intent.

### 3.3 Returned ACH (S-14, AC-34)

AC-34: *Given R1's ACH payment for December was marked Paid, When the processor reports it
returned, Then the payment shows Returned, the month counts as unpaid, the community's
returned-payment fee is added, and R1 and the manager are notified.*

- Trigger events (Proposed, owner: Sandeep Garg; must be confirmed in Stripe's test mode with its
  ACH return test account numbers before the design is final): a failure reported for a
  PaymentIntent whose Payment is already `Paid` (`charge.failed` / `payment_intent.payment_failed`
  after success), and `charge.dispute.created` on an ACH charge (customer-initiated return).
- Effect, in one transaction under the unit-row lock (same lock as D35/F-01):
  1. `UPDATE payments SET status='Returned', returned_on=%s, return_reason=%s WHERE id=%s AND status='Paid'`.
  2. Insert one `fees` row `(unit_id, billing_month, kind='returned_payment', amount_cents =
     communities.returned_payment_fee_cents, payment_id)`, UNIQUE on `(payment_id, kind)`
     (INV-71). Zero or null fee: no row.
  3. Queue notifications to the unit's resident and the community's managers (NFR-6; until S-12
     exists, write to a `notifications` outbox table). Proposed, owner: Team.
- The month is unpaid again automatically: INV-9's partial unique index covers only `Paid`.
- **Re-charging a returned month:** Proposed, owner: Team — the run does **not** retry a
  `Returned` month automatically (risk of repeated returns and bank fees); the manager records a
  manual payment (D27) or the resident pays one-off. Needs D25/D35 wording.
- `returned_payment_fee_cents` per community (E-10: "each community's fee"); default null. Values
  come from each community's governing documents, not from this design.

## 4. Token storage rules (INV-8, NFR-3)

- Stored: `cus_...` on a new `stripe_customers` row (per user per community; Proposed) and
  `pm_...` in `schedules.token`; `pi_...` in `payments.processor_intent_id`; `ch_`/`pi_` in
  `processor_id`. Never stored: card number, CVC, expiry, bank account or routing number, client
  secrets, Financial Connections access tokens.
- Display data allowed (Proposed, owner: Team): `brand`, `last4`, `bank_name`, `funding` in a new
  `schedules.display` column, so S-17 can show "Visa •••• 4242"; still no `token` in any response.
- Tokens, client secrets and webhook payloads are never logged; a log filter redacts
  `pm_`, `seti_`, `pi_..._secret_`, `whsec_`, `sk_`, `rk_`. INV-73.
- Bound `schedules.token` length to 255 (S-6 risk P-06). Proposed.

## 5. Webhooks — `POST /webhooks/stripe`

- No session or `X-User-Id`; exempt from the CSRF Origin rule. Authenticated only by
  `Stripe-Signature` verified against `STRIPE_WEBHOOK_SECRET` with a tolerance of 300 s; bad or
  missing signature → `400 "Invalid signature"`. Raw body is read before JSON parsing.
- Each event id is inserted into `stripe_events (event_id UNIQUE, type, received_at,
  processed_at)`; a duplicate returns `200` and does nothing (INV-69). `livemode: true` → `400`.
- Payment found by `processor_intent_id` (fallback `metadata.payment_id`); unknown → `200`, logged.
- Transitions are only those of INV-70; an event that would make any other transition (out-of-order
  delivery, e.g. `payment_failed` after `succeeded` without a return) is stored and flagged for the
  manager, not applied. Proposed, owner: Team.
- Events handled: `payment_intent.succeeded`, `payment_intent.payment_failed`, `charge.failed`,
  `charge.dispute.created`, `setup_intent.setup_failed` (informational). Final list: Proposed.
- Local testing uses the Stripe CLI (`stripe listen --forward-to`), a developer tool, not a
  Python dependency.

## 6. Card fee (S-18, AC-38, DD-9) — OFF by default

- A fee is added only when **all** hold: `settings.CARD_FEE_ENABLED` is true (default false);
  the community's `state` is in `settings.CARD_FEE_STATES` (default empty); `communities.card_fee_enabled`
  is true (default false); and Stripe reports `card.funding = credit`.
- `fee_cents = ceil(dues_cents * CARD_FEE_BPS / 10000) + CARD_FEE_FIXED_CENTS`, integer cents (D3).
  Values: Proposed, owner: Sandeep Garg (legal check).
- Payment stores `dues_cents`, `fee_cents`, and `amount_cents = dues_cents + fee_cents` (charged).
  The community receives the full dues (AC-38) because the fee covers Stripe's charge; reporting
  uses `dues_cents`.
- Shown before confirming: `POST /communities/{cid}/payment-schedules/quote` (or a field on the
  payment-setup response) returns `{dues_cents, fee_cents, total_cents}` for the saved method;
  the page shows all three and requires an explicit confirm. Shown on the receipt (§7).
- **Conflict resolved (Gustavo Abreu, 2026-12-08):** follow DD-9. The fee applies to credit
  cards only, never to debit or ACH; AC-38 is to be reworded to say so before S-18 is accepted.
  The DD-9 legal check is still required and the fee stays off until it is done.
- Legal note (not legal advice): surcharging rules differ by state and by card network rules
  (including advance notice to the networks and caps). This is why the feature is off; DD-9's
  legal check must clear each community's state before `CARD_FEE_STATES` lists it.

## 7. Balance and receipts (S-17, AC-37)

`GET /communities/{cid}/balance` (resident of the unit, or a manager of the community with
`?unit_id=`; everyone else 404, like INV-16). Returns:

```
{unit_id, billing_month, dues_cents, amount_due_cents, next_charge_date, schedule_method_display,
 last_payment: PaymentOut|null, open_fees: [{kind, amount_cents, billing_month}],
 receipts: [{payment_id, billing_month, paid_at, dues_cents, fee_cents, amount_cents, method, last4}]}
```

- `amount_due_cents` = current month's dues if the month has no `Paid` or `Pending` Payment, plus
  unpaid fees. Earlier unpaid months: Proposed, owner: Team (OQ3 says they are handled manually;
  showing them may be expected by residents, INT-04:P08).
- A receipt exists for each `Paid` Payment; a `Returned` one shows as returned, not as a receipt.
- Receipt as a page view first; PDF or email receipts later. Proposed, owner: Team.

## 8. New dependencies — need human approval (none added)

| Need | Candidate |
|---|---|
| Stripe API (Python) | `stripe` (pinned exact version in `requirements.txt`) |
| Stripe UI (page) | `@stripe/stripe-js`, `@stripe/react-stripe-js` (npm, in `package-lock.json`) |
| Webhook testing | Stripe CLI (developer tool only) |

## 9. Tests (new, unlocked folder; none run yet)

FakeProcessor stays the default for every existing test. New: a `FakeStripe` HTTP stub for
`StripeTestProcessor` mapping (each row of §3.1), signed webhook fixtures (valid, bad signature,
duplicate event, livemode), the `sk_live_` start-up refusal, Returned transition and fee
uniqueness (AC-34), fee off/on matrix (AC-38), balance visibility (AC-37). Optional, not in CI: a
manual Stripe test-mode run with test cards (`4242…`, `4000 0000 0000 0002`) and ACH test accounts.

## 10. Open questions

- Q-1 ACH charging behind `ACH_CHARGING_ENABLED` vs on by default (test_f04). Owner: Team.
- Q-2 AC-38 vs DD-9 on debit cards. Owner: Sandeep Garg.
- Q-3 Exact Stripe events that mean an ACH return; verify in test mode. Owner: Sandeep Garg.
- Q-4 Automatic re-charge of a Returned month. Owner: Team.
- Q-5 `RunResult.submitted` vs counting ACH in `skipped`. Owner: Team.
- Q-6 Stripe Customer per user or per unit (ownership changes, S-15). Owner: Gustavo Abreu.
- Q-7 Who receives the returned-payment fee in accounting, and how it is paid. Owner: Team.
- Q-8 Off-session `requires_action` handling. Owner: Team.
