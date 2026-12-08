# NFR-1 Sign-in: invite-only magic link, session cookie, TOTP for managers and board

**Status:** DRAFT prepared by Claude Code for human review. Nothing here is implemented. `docs/` is
human-owned: this text becomes a patch only after a team member approves it.

**Decided by Gustavo Abreu (2026-12-08):** invite-only accounts; sign-in by email magic link; a
session cookie; MFA by TOTP for managers and board members. Every other point is marked
"Proposed, owner: ...".

**Traces to:** NFR-1 (review doc: "No endpoint accepts a bare user id; MFA for managers and board;
sessions expire after inactivity"), S-1 D1 and D14 (today: `X-User-Id`), S-1 R2/D3 (hidden = 404),
NFR-2 (role end dates), DD-3 (board access ends on the next request), ADR 0002. ADR draft:
`adr-0008-magic-link-sign-in.md`.

## 1. Scope

In: invites, magic-link sign-in, sessions, logout, TOTP enrolment and check, the change to
`app/auth.py::current_user`, a test-only header path, start-up checks.
Out: passwords, OIDC/social login, self-sign-up, SMS codes, account recovery beyond recovery codes
(see §9 Q-4), user profile editing.

## 2. Flows

### 2.1 Invite (decided: invite-only)

1. A manager of community C calls `POST /auth/invite` with `{email, role, unit_id}` for C.
2. Allowed roles: `resident` (a `unit_id` of C is required) and `board_member` (no unit).
   Proposed, owner: Gustavo Abreu — a manager cannot invite a `manager` or `admin`; those come
   from an admin only (seed or a later admin endpoint).
3. The server stores an `invites` row with the **SHA-256 hash** of a 256-bit random token
   (`secrets.token_urlsafe(32)`), expiry `INVITE_TTL_HOURS`, and sends one email with the link
   `APP_ORIGIN/app/#/accept?token=<token>`.
4. Accepting (`POST /auth/verify` with the invite token) creates the user if no user has that
   email, adds the membership, marks the invite used, and starts a session (§2.3).
5. A re-invite to the same email and community revokes the earlier unused invite.
   Proposed, owner: Team.

### 2.2 Magic link

1. `POST /auth/request-link {email}` always returns `202 {"status": "sent"}`, whether or not the
   email belongs to an active user (anti-enumeration, §7 T-1). Only an existing, not-disabled user
   with at least one current membership gets an email.
2. The link token is 256-bit random, stored only as SHA-256, single use, valid for
   `MAGIC_LINK_TTL_MINUTES`. Requesting a new link invalidates earlier unused links for that user.
   Proposed, owner: Team.
3. **The link opens the page, not the API.** The page then calls `POST /auth/verify {token}`.
   A GET must never consume a token, because mail scanners prefetch links (§7 T-3).
4. `POST /auth/verify` consumes the token atomically:
   `UPDATE login_tokens SET used_at = now WHERE token_hash = %s AND used_at IS NULL AND expires_at > now RETURNING user_id`.
   Zero rows: `401 "Invalid or expired link"` (one message for unknown, used and expired).

### 2.3 Session

- On verify, the server creates a `sessions` row keyed by the SHA-256 of a new 256-bit id and sets
  `Set-Cookie: __Host-cc_session=<id>; HttpOnly; Secure; SameSite=Strict; Path=/`.
  `__Host-` forbids a `Domain` attribute and requires `Secure`.
  SameSite=Strict vs Lax: Proposed, owner: Team (Strict works because the cookie is set by the
  page's own `POST /auth/verify`, not by the email link).
- Idle expiry `SESSION_IDLE_MINUTES` and absolute expiry `SESSION_ABSOLUTE_HOURS` (named settings;
  values Proposed, owner: Team). `last_seen_at` is updated at most once a minute to limit writes.
- The session id is rotated (new row, old one revoked) when TOTP is verified, to stop fixation.
- Role and membership are still read from `memberships` on every request by `app/access.py`, so a
  removed role takes effect on the next request (DD-3) without touching sessions.

### 2.4 TOTP (decided: managers and board)

- Applies to any user with a current `manager`, `admin` or `board_member` membership (setting
  `MFA_ROLES`). Including `admin`: Proposed, owner: Gustavo Abreu.
- **Enrolment:** a session that is not yet MFA-verified, for a user who has no confirmed TOTP, may
  call only `/auth/totp/enroll`, `/auth/totp/confirm`, `/auth/logout` and `GET /auth/me`.
  `enroll` returns the `otpauth://` URI and the base32 secret once (RFC 6238, SHA-1, 6 digits,
  30 s). `confirm {code}` stores `confirmed_at`, marks the session MFA-verified, rotates it, and
  returns 10 one-time recovery codes (stored hashed). Count: Proposed, owner: Team.
- **Check:** `POST /auth/totp/verify {code}` accepts the current step ±1. The accepted step is stored
  in `totp.last_used_step`, and a code for a step `<=` that value is refused (replay, §7 T-4).
  Five failures lock TOTP for the session for `TOTP_LOCKOUT_MINUTES`. Proposed, owner: Team.
- **At rest:** the TOTP secret is encrypted with a key from `COMMUNITYCONNECT_TOTP_KEY` (never in
  the database). Proposed, owner: Team; needs a crypto library (§8).
- Until verified, every other endpoint returns `401 "MFA required"` (new contract message).

### 2.5 Logout

`POST /auth/logout` sets `revoked_at` on the session and returns `204` with an expired cookie.
Proposed, owner: Team: `POST /auth/logout-all` revokes every session of the caller.

## 3. Migration away from `X-User-Id`

`app/auth.py::current_user` stays the one function that names the caller (S-1 D1, D14 keep their
"one function" rule; their header rule is amended). It branches on `settings.AUTH_MODE`:

| AUTH_MODE | Caller comes from | Allowed when |
|---|---|---|
| `session` | `__Host-cc_session` cookie → `sessions` row (not revoked, not idle-expired, not past absolute expiry) → `user_id`; MFA rule of §2.4 | always; **required** when `ENVIRONMENT = production` |
| `header` (**TEST-ONLY**) | exactly today's code: one `X-User-Id` header, `^[1-9][0-9]*$`, existing user, else `401 "Unknown user"` | only when `ENVIRONMENT != production` |

- Failures in session mode keep the existing contract: `401 "Unknown user"` for no, unknown or
  expired session (so the error body shape and message are unchanged), and `401 "MFA required"`.
- In `session` mode an `X-User-Id` header is ignored, never trusted (INV-60).
- **Start-up check** (in the same place that runs `processor.configure_from_settings()`): if
  `ENVIRONMENT = production` and `AUTH_MODE != session`, the process refuses to start. The same
  check refuses `DEMO_MODE` in production (NFR-4).
- Header mode logs one WARNING at start-up: "TEST-ONLY header authentication is on".
- The page (`web/src/api/data.js`) sends `credentials: "same-origin"` and stops sending
  `X-User-Id` in session mode; the user selector is shown only in header mode. The
  characterization tests in `tests/characterization/` pin `data.js` and would need a human-approved
  update (they are not in the lock scope, but their expected values may not be changed by an agent).

### 3.1 Keeping the locked suites working — NEEDS A TEAM DECISION

`tests/acceptance/` (tag `m2-tests-locked`) and `tests/api/` (tag `final-tests-locked`) send
`X-User-Id` through `tests/conftest.py::World.h` and `tests/api/conftest.py`, and test 401 on a
missing or repeated header (`tests/api/test_contract_errors_api.py:66-86`). All of these files are
locked; `pytest.ini` and a root `conftest.py` are also locked, so the suite itself cannot select a
mode. `seed.create_user()` inserts `users DEFAULT VALUES`, so a new `email` column must be nullable.

| Option | How tests get header mode | Risk |
|---|---|---|
| **A (recommended)** `AUTH_MODE` defaults to `header` when `ENVIRONMENT` is unset or `development`/`test`; `session` is required in `production` | nothing changes; `python -m pytest` works as AGENTS.md says | a deploy that forgets `ENVIRONMENT=production` runs with header auth. Mitigations: deploy templates set it; header mode refuses to bind a non-loopback host unless `ENVIRONMENT=test` (Proposed); a CI check on the production config |
| B `AUTH_MODE` defaults to `session`; `make test` and CI export `COMMUNITYCONNECT_AUTH_MODE=header` | needs a Makefile/CI change only | a bare `python -m pytest` fails with 401 everywhere, contradicting the AGENTS.md command and the lock evidence |
| C Rewrite the suites to sign in | a human edits locked files with ledger entries | breaks the lock; large churn |

Proposed, owner: Team (architecture lead Sandeep Garg). Either A or B changes an assumption the
locked tests rely on (that the header names the caller), so the decision and its ledger entry come
before any code. New session-mode tests go in a new, unlocked folder (e.g. `tests/auth/`) and set
`AUTH_MODE=session` with `monkeypatch`.

## 4. Data (rows for docs/backend-design.md §1; full rows in the amendment)

`users` + `email` (nullable, unique on `lower(email)`), `disabled_at`; new `invites`,
`login_tokens`, `sessions`, `totp`, `recovery_codes`; `memberships` + `ends_on` for NFR-2/DD-3
(Proposed, owner: Kundan Singh). All token-like values are stored only as SHA-256 hex.

## 5. Endpoints (contract rows in the amendment)

`POST /auth/invite`, `POST /auth/request-link`, `POST /auth/verify`, `POST /auth/logout`,
`GET /auth/me`, `POST /auth/totp/enroll`, `POST /auth/totp/confirm`, `POST /auth/totp/verify`.

## 6. Settings (named, in `app/settings.py`)

`ENVIRONMENT`, `AUTH_MODE`, `APP_ORIGIN`, `SESSION_IDLE_MINUTES`, `SESSION_ABSOLUTE_HOURS`,
`MAGIC_LINK_TTL_MINUTES`, `INVITE_TTL_HOURS`, `LINK_REQUESTS_PER_HOUR`, `MFA_ROLES`,
`TOTP_LOCKOUT_MINUTES`, `TOTP_KEY` (secret), `EMAIL_BACKEND`, `EMAIL_FROM`, SMTP settings.
Values: Proposed, owner: Team (see amendment §6).

## 7. Threats and mitigations

| ID | Threat | Mitigation |
|---|---|---|
| T-1 | Account enumeration via request-link or invite | Same `202` body and similar timing for every email (send email off the request path); invite errors visible only to managers of that community |
| T-2 | Link brute force / flooding a mailbox | 256-bit tokens; `LINK_REQUESTS_PER_HOUR` per email and per IP (DB-counted, no new dependency); generic response when limited |
| T-3 | Replay or prefetch of a link | single use, atomic consume, short TTL, consumed only by `POST /auth/verify`, never by GET; new link invalidates older ones |
| T-4 | TOTP replay or guessing | `last_used_step`; ±1 step window; lockout; recovery codes hashed and single use |
| T-5 | CSRF on cookie sessions | `SameSite=Strict`; every unsafe method (POST/PUT/PATCH/DELETE) with a session cookie must carry `Origin` equal to `APP_ORIGIN` (else `403 "Forbidden"`, new message, Proposed); JSON bodies only; CORS not opened. `/webhooks/stripe` is exempt and has no cookie path |
| T-6 | Session theft | HttpOnly, Secure, `__Host-` prefix; DB stores only the hash; idle and absolute expiry; rotation on MFA; logout revokes server-side |
| T-7 | Session fixation | new id on verify and on MFA |
| T-8 | Token leakage in logs or Referer | tokens in URL fragment (`#/accept?token=`), not query; `Referrer-Policy: no-referrer`; never log tokens, cookies or `Authorization` |
| T-9 | Header auth left on in production | start-up refusal (§3); INV-60 |
| T-10 | Former member keeps access | membership read per request; `ends_on`; disabling a user revokes all sessions |
| T-11 | Email account takeover = app takeover | accepted residual risk for residents; MFA for managers and board |

## 8. New dependencies — need human approval (none added)

| Need | Candidate | Note |
|---|---|---|
| TOTP | `pyotp` | or ~40 lines over stdlib `hmac`/`hashlib`; Proposed, owner: Team |
| Encrypt TOTP secrets | `cryptography` (Fernet) | no stdlib equivalent |
| Email | stdlib `smtplib` (no dependency) or a provider SDK (e.g. `postmarker`, `sendgrid`) | Proposed: stdlib SMTP + a console backend for dev |
| QR code on enrolment (optional) | `qrcode` (Python) or `qrcode` (npm) | can be skipped: show the secret and `otpauth://` link |

Rate limiting, token hashing and cookies need nothing new (stdlib `secrets`, `hashlib`; Starlette).

## 9. Open questions

- Q-1 AUTH_MODE option A/B/C (§3.1). Owner: Team. **Blocking.**
- Q-2 Session and link durations (§6). Owner: Team.
- Q-3 Who invites managers and admins. Owner: Gustavo Abreu.
- Q-4 Lost authenticator and no recovery codes: manual reset by an admin with identity check?
  Owner: Team.
- Q-5 Email provider and sending domain (SPF/DKIM/DMARC). Owner: Team.
- Q-6 New 401/403 messages ("MFA required", "Invalid or expired link", "Forbidden") must go into
  backend-design §3/§4 and S-1 before tests (API contract rule).
- Q-7 Amend S-1 D1 and D14 (and §2 non-goal "No real sign-in") first, per the contract rule.
