# Amendment draft to docs/backend-design.md for NFR-1 (sign-in) and NFR-3 (Stripe)

**Status:** DRAFT prepared by Claude Code. Rows to add to `docs/backend-design.md` once the team
approves `NFR-1-sign-in.md`, `S-6-finish-NFR-3-stripe.md`, ADR 0008 and ADR 0009, and after S-1 and
S-6 are amended first (API contract rule). Owner of backend-design: Sandeep Garg. Every row is
"Proposed, owner: Team" unless it restates a 2026-12-08 decision by Gustavo Abreu. "Enforced at"
names a future build task; nothing below exists yet.

## §1 Data model — new and changed rows

| Table | Field | Type | Required | Unique / key | Constraint and meaning |
|---|---|---|---|---|---|
| users | email | TEXT | no | UNIQUE on `lower(email)` | Nullable so `seed.create_user()` (locked tests) still works; set from an accepted invite |
| | disabled_at | TEXT | no | | UTC; a disabled user's sessions are revoked and links refused |
| memberships | ends_on | TEXT | no | | `YYYY-MM-DD`; access ends after this date (NFR-2, DD-3) |
| invites | id | BIGINT | yes | PK | |
| | community_id | BIGINT | yes | | FK communities |
| | unit_id | BIGINT | no | | FK units; required for `resident`, same community |
| | role | TEXT | yes | | `resident` or `board_member` (managers cannot invite managers) |
| | email | TEXT | yes | | stored lower-cased |
| | token_hash | TEXT | yes | UNIQUE | SHA-256 hex of the invite token; the token itself is never stored |
| | invited_by | BIGINT | yes | | FK users; a manager of the community |
| | expires_at, used_at, revoked_at, created_at | TEXT | expires/created yes | | UTC |
| login_tokens | id | BIGINT | yes | PK | |
| | user_id | BIGINT | yes | | FK users |
| | token_hash | TEXT | yes | UNIQUE | SHA-256 hex |
| | expires_at, used_at, created_at | TEXT | expires/created yes | | single use: consumed by `UPDATE … WHERE used_at IS NULL AND expires_at > now` |
| sessions | id | BIGINT | yes | PK | |
| | id_hash | TEXT | yes | UNIQUE | SHA-256 hex of the cookie value |
| | user_id | BIGINT | yes | | FK users |
| | created_at, last_seen_at, expires_at | TEXT | yes | | absolute expiry = created + SESSION_ABSOLUTE_HOURS |
| | mfa_verified_at, revoked_at | TEXT | no | | |
| totp | user_id | BIGINT | yes | PK | FK users |
| | secret_enc | TEXT | yes | | encrypted with TOTP_KEY |
| | confirmed_at | TEXT | no | | null until the first code is confirmed |
| | last_used_step | BIGINT | no | | replay guard |
| recovery_codes | user_id, code_hash | BIGINT, TEXT | yes | UNIQUE (user_id, code_hash) | used_at TEXT null |
| auth_attempts | key, window_start, count | TEXT, TEXT, INTEGER | yes | PK (key, window_start) | rate limit for request-link and TOTP (per email, per IP) |
| communities | state | TEXT | no | | two-letter US state; card-fee eligibility (DD-9) |
| | card_fee_enabled | BOOLEAN | yes | | default `false` (DD-9) |
| | returned_payment_fee_cents | BIGINT | no | | >= 0; null = no fee (S-14) |
| stripe_customers | user_id, community_id | BIGINT | yes | PK (user_id, community_id) | `customer_id` TEXT UNIQUE (`cus_…`) |
| schedules | token | TEXT | yes | | now `pm_…` in Stripe mode; `char_length <= 255` |
| | display | JSONB | no | | `{brand, last4, funding, bank_name}` only; never card or account numbers |
| payments | status | TEXT | yes | | `Pending`, `Paid`, `Failed` **or `Returned`** |
| | dues_cents | BIGINT | yes | | > 0; dues at creation (D30). Backfilled = amount_cents |
| | fee_cents | BIGINT | yes | | >= 0, default 0; CHECK `amount_cents = dues_cents + fee_cents` |
| | processor_intent_id | TEXT | no | UNIQUE | `pi_…`, stored before confirm (amends D20) |
| | paid_at, returned_on | TEXT | no | | UTC / `YYYY-MM-DD` |
| | return_reason | TEXT | no | | ACH return code, e.g. `R01` |
| fees | id | BIGINT | yes | PK | |
| | unit_id, billing_month, kind, amount_cents, payment_id, created_at, paid_at | | | UNIQUE (payment_id, kind) | `kind = 'returned_payment'`; amount > 0 |
| stripe_events | event_id | TEXT | yes | UNIQUE | `type`, `received_at`, `processed_at`, `outcome` |
| notifications | id, user_id, kind, payload, created_at, sent_at | | | | outbox for S-14 notices until S-12/NFR-6 |

All additive (`ADD COLUMN IF NOT EXISTS`, new tables), in the style of S-6 D32/D35.

## §2 Invariants — INV-60 upward

| ID | Rule | Source | Enforced at |
|---|---|---|---|
| INV-60 | With `AUTH_MODE = session`, no endpoint names the caller from a header; `X-User-Id` is ignored. The process refuses to start with `ENVIRONMENT = production` and `AUTH_MODE != session` (or `DEMO_MODE` on) | NFR-1, NFR-4 | `auth.current_user`; start-up check |
| INV-61 | Invite and magic-link tokens are stored only as SHA-256, used at most once, and refused after expiry | NFR-1 | atomic consume in `auth` (SQL in `app/auth.py`) |
| INV-62 | A session past SESSION_IDLE_MINUTES idle, past its absolute expiry, revoked, or of a disabled user names no caller (401 "Unknown user") | NFR-1 | `auth.current_user` |
| INV-63 | A user with a role in MFA_ROLES reaches only `/auth/*` until the session is TOTP-verified (401 "MFA required") | NFR-1 (decided) | `auth.current_user` |
| INV-64 | A TOTP code is accepted at most once (step > last_used_step) | NFR-1 | `auth` |
| INV-65 | `POST /auth/request-link` gives the same status and body for every email | NFR-1 | route |
| INV-66 | A cookie-authenticated POST/PUT/PATCH/DELETE without `Origin = APP_ORIGIN` is refused (403) | NFR-1 | middleware |
| INV-67 | Only a manager of the community invites, only `resident` (unit in that community) or `board_member` | NFR-1, S-1 D17 | `access.require_manager`, `require_unit_in_community` |
| INV-68 | With `PROCESSOR = stripe_test`, start-up refuses a live or missing key; any `livemode: true` object stops the run, any such event is rejected | NFR-3, CLAUDE.md | `processor.configure_from_settings`; processor; webhook |
| INV-69 | A webhook is processed only with a valid signature, and each event id at most once | NFR-3 | `/webhooks/stripe`; `stripe_events.event_id UNIQUE` |
| INV-70 | Payment transitions are only `Pending → Paid`, `Pending → Failed` (run or webhook) and `Paid → Returned` (ACH, webhook only). Amends INV-13 | S-6 D35, S-14 | `WHERE status = …` guards in `db.finish_payment` and `db.return_payment` |
| INV-71 | A Returned payment no longer makes its month Paid, and adds at most one returned-payment fee | AC-34 | partial index (Paid only, INV-9); `fees UNIQUE (payment_id, kind)` |
| INV-72 | `fee_cents = 0` unless CARD_FEE_ENABLED, the community's state is in CARD_FEE_STATES, `card_fee_enabled`, and Stripe funding is `credit`; `amount_cents = dues_cents + fee_cents` | S-18, DD-9 | fee function in `payments.py`; DB CHECK |
| INV-73 | No card or bank number reaches the API or logs; `token`, client secrets and Stripe ids other than receipts' display data are never returned or logged. Extends INV-8 | NFR-3 | hosted UI; response models; log redaction filter |
| INV-74 | A unit's balance and receipts are shown only to that unit's resident or a manager of the community; everyone else gets 404 | S-17, INV-16 | `access.require_payment_viewer` |
| INV-75 | One Payment maps to at most one PaymentIntent: the Stripe idempotency key is `{STRIPE_IDEMPOTENCY_PREFIX}:{D4 key}`, and a replay with a stored `processor_intent_id` retrieves that intent instead of creating one | S-6 D4, D26 | `StripeTestProcessor`; `payments.processor_intent_id UNIQUE` |
| INV-76 | A saved schedule's token is a SetupIntent-verified PaymentMethod of the caller's own Stripe Customer, whose type (and card funding) matches `method` | NFR-3 | schedule route in Stripe mode |

## §3 Error shape — new messages

`401 "MFA required"`, `401 "Invalid or expired link"`, `403 "Forbidden"` (CSRF Origin),
`400 "Invalid signature"` (webhook), `422 "Payment method not verified"`,
`422 "Card type does not match"`, `429 "Too many requests"`. Body stays `{"detail": "<message>"}`.

## §4 API contract — new rows

Caller column: in session mode, from the cookie; in TEST-ONLY header mode, from `X-User-Id` as today.

| Method and path | Request body | Success | Errors | ACs / NFR |
|---|---|---|---|---|
| `POST /auth/invite` | `{"community_id": int, "email": str, "role": str, "unit_id": int\|null}` | `201 {id, community_id, role, unit_id, email, expires_at}` | 401; 404 (not a manager there, unit not in community); 422 "Invalid request body", "Invalid email", "Unknown role", "Unit is required" | NFR-1 |
| `POST /auth/request-link` | `{"email": str}` | `202 {"status": "sent"}` always | 422 "Invalid request body"; 429 | NFR-1 |
| `POST /auth/verify` | `{"token": str}` | `200 {user_id, mfa_required, mfa_enrolled}` + `Set-Cookie` | 401 "Invalid or expired link"; 429 | NFR-1 |
| `POST /auth/logout` | — | `204`, cookie cleared | 401 | NFR-1 |
| `GET /auth/me` | — | `200 {user_id, email, memberships: [{community_id, community_name, role, unit_id}], mfa_verified}` | 401 | NFR-1, S-3 |
| `POST /auth/totp/enroll` | — | `200 {otpauth_uri, secret}` (once) | 401; 409 "TOTP already enrolled" | NFR-1 |
| `POST /auth/totp/confirm` | `{"code": str}` | `200 {recovery_codes: [str]}`; session rotated | 401; 422 "Invalid code"; 429 | NFR-1 |
| `POST /auth/totp/verify` | `{"code": str}` (or a recovery code) | `204`; session rotated | 401; 422 "Invalid code"; 429 | NFR-1 |
| `POST /communities/{cid}/payment-setup` | `{"method": str}` | `200 {client_secret, publishable_key}` | 401; 404 (not a resident); 422 "Unknown method"; 503 "Payments unavailable" | NFR-3 |
| `POST /communities/{cid}/payment-schedules` (changed) | unchanged shape; in Stripe mode `token` is a SetupIntent id | `201 ScheduleOut` (+ `display`) | as today, plus 422 "Payment method not verified", "Card type does not match" | AC-18, AC-38 |
| `GET /communities/{cid}/payment-schedules/quote` | — | `200 {dues_cents, fee_cents, total_cents}` | 401; 404; 409 "Dues are not set" | AC-38 |
| `POST /webhooks/stripe` | raw Stripe event | `200 {"received": true}` | 400 "Invalid signature"; 400 (livemode) | AC-34, NFR-3 |
| `GET /communities/{cid}/balance[?unit_id=]` | — | `200 BalanceOut` | 401; 404 (INV-74); 422 "Invalid unit" | AC-37 |

**Response models:** `PaymentOut` gains `dues_cents`, `fee_cents`, `returned_on` (status may be
`Returned`) — this changes a locked-test-visible model; whether the locked tests compare the full
`PaymentOut` dict must be checked before adding fields. `BalanceOut` as in the S-6 finish draft §7.

## §5 Check order — additions

Step 1 (caller) gains: session valid → MFA verified (401 "MFA required"). A new step 0 for
cookie-authenticated unsafe methods: Origin check (403). `/auth/request-link`, `/auth/verify` and
`/webhooks/stripe` have no step 1; the webhook's first check is the signature (400).

## §6 Runtime settings — new rows

| Setting | Environment variable | Default (Proposed) | Purpose |
|---|---|---|---|
| ENVIRONMENT | `COMMUNITYCONNECT_ENVIRONMENT` | `development` | `development`, `test`, `staging`, `production` |
| AUTH_MODE | `COMMUNITYCONNECT_AUTH_MODE` | `header` outside production (option A) — **team decision** | `session` or TEST-ONLY `header` |
| APP_ORIGIN | `COMMUNITYCONNECT_APP_ORIGIN` | `http://localhost:8000` | links in email; CSRF Origin check |
| SESSION_IDLE_MINUTES | `COMMUNITYCONNECT_SESSION_IDLE_MINUTES` | 30 | NFR-1 inactivity expiry |
| SESSION_ABSOLUTE_HOURS | `COMMUNITYCONNECT_SESSION_ABSOLUTE_HOURS` | 12 | absolute expiry |
| MAGIC_LINK_TTL_MINUTES | `…_MAGIC_LINK_TTL_MINUTES` | 15 | |
| INVITE_TTL_HOURS | `…_INVITE_TTL_HOURS` | 72 | |
| LINK_REQUESTS_PER_HOUR | `…_LINK_REQUESTS_PER_HOUR` | 5 | per email and per IP |
| MFA_ROLES | `…_MFA_ROLES` | `manager,admin,board_member` | decided: manager and board; admin Proposed |
| TOTP_LOCKOUT_MINUTES | `…_TOTP_LOCKOUT_MINUTES` | 15 | after 5 failures |
| TOTP_KEY | `COMMUNITYCONNECT_TOTP_KEY` | none (required in session mode) | secret encryption |
| EMAIL_BACKEND | `…_EMAIL_BACKEND` | `console` | `console` or `smtp`; `console` refused in production |
| EMAIL_FROM, SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASSWORD | `…` | placeholders | |
| STRIPE_TEST_KEY | `STRIPE_TEST_KEY` (existing name, D20) | none | must start `sk_test_`/`rk_test_` |
| STRIPE_PUBLISHABLE_KEY | `STRIPE_PUBLISHABLE_KEY` | none | must start `pk_test_` |
| STRIPE_WEBHOOK_SECRET | `STRIPE_WEBHOOK_SECRET` | none | `whsec_…` |
| STRIPE_IDEMPOTENCY_PREFIX | `…_STRIPE_IDEMPOTENCY_PREFIX` | `{ENVIRONMENT}:{DATABASE_SCHEMA}` | INV-75 |
| ACH_CHARGING_ENABLED | `…_ACH_CHARGING_ENABLED` | off | keeps D34 behaviour until the team flips it |
| CARD_FEE_ENABLED | `…_CARD_FEE_ENABLED` | **off** | DD-9 legal check |
| CARD_FEE_STATES | `…_CARD_FEE_STATES` | empty | comma list of states cleared by the legal check |
| CARD_FEE_BPS, CARD_FEE_FIXED_CENTS | `…` | unset (feature off) | values from the legal/finance check, owner Sandeep Garg |

The `(unused) STRIPE_TEST_KEY` row in today's §6 is replaced by the Stripe rows above.
