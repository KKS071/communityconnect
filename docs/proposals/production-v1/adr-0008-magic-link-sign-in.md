# ADR 0008: Invite-only magic-link sign-in with a session cookie and TOTP for managers and board

**Status:** DRAFT (proposed for team review). The chosen option is decided; the details marked
Proposed are not. Note: no ADR 0007 exists in `docs/adr/`; the team may renumber.

## Context

Every endpoint reads the caller from `X-User-Id` (S-1 D1, D14; `app/auth.py::current_user`), and
the page picks it from a dropdown, so anyone can act as anyone. NFR-1 (P0) requires real sign-in,
invite-only accounts linked to a unit or role, MFA for managers and board, and inactivity expiry,
before real residents or money. The locked suites (`tests/acceptance/`, `tests/api/`) send
`X-User-Id`.

## Options

| Option | DI | PI | R | Notes |
|---|---|---|---|---|
| OIDC with an external identity provider | + MFA and recovery handled by the IdP | − residents need an IdP account; extra service | 0 | Vendor and cost decision; heavier for a small HOA user base |
| Passwords + TOTP | 0 password storage, reset flows, breach risk | − | 0 | Most code and most risk |
| **Invite-only email magic link, session cookie, TOTP for managers and board** | + no passwords; server-side sessions revocable | + residents need only email | + stdlib for tokens and cookies | Security rests on the mailbox; MFA covers the privileged roles |

## Decision

**Decided by:** Gustavo Abreu (2026-12-08 choice): invite-only accounts, email magic link,
session cookie, TOTP MFA for managers and board.

Proposed, owner: Team (details in `NFR-1-sign-in.md`):
- 256-bit tokens stored only as SHA-256; single use; consumed by `POST /auth/verify` from the page,
  never by a GET.
- `__Host-` cookie, HttpOnly, Secure, SameSite=Strict; idle and absolute expiry as named settings;
  rotation on MFA; Origin check on unsafe methods.
- `current_user` stays the single function and branches on `AUTH_MODE`; `header` is TEST-ONLY and
  refused at start-up when `ENVIRONMENT = production`. Default for non-production (option A or B)
  is a **team decision** because it touches the locked tests' assumptions.
- New dependencies for approval: `pyotp` (or stdlib), `cryptography`; email via stdlib `smtplib`.

## Consequences

- **Easier:** NFR-1 met; removed roles and logout take effect on the next request; no passwords.
- **Harder, and the later cost:**
  - Email delivery becomes critical (NFR-6); a lost mailbox means a lost account for residents.
  - Lost authenticators need a recovery procedure (open).
  - Two auth modes exist; a misconfigured `ENVIRONMENT` is the main residual risk.
  - S-1 D1, D14, the S-1 non-goal "No real sign-in", backend-design §3–§5, and the page's user
    selector must be amended first; `tests/characterization/` pins `data.js` and needs a
    human-approved update.
