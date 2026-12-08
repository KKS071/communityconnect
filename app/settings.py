"""Named settings for values the interviews have not settled (S-1 D8, D16).

Code reads these as ``settings.NAME`` when it uses them, never copies them at import, so tests
can override them. Never hard-code these values anywhere else (AGENTS.md)."""

import os

# Provisional defaults (S-1 D8); not settled by any interview.
REQUEST_CATEGORIES = ["Plumbing", "Electrical", "Landscaping", "Pool", "Other"]
MAX_DESCRIPTION_CHARS = 2000

# PostgreSQL connection and schema (S-1 D12, D16).
DATABASE_URL = os.environ.get(
    "COMMUNITYCONNECT_DATABASE_URL",
    "postgresql://postgres:postgres@localhost:5432/communityconnect",
)
DATABASE_SCHEMA = os.environ.get("COMMUNITYCONNECT_DB_SCHEMA", "public")

# S-6 D15: provisional defaults from our proposal, not from interviews. Code reads them as
# settings.NAME when used, so tests can override them.
RETRY_DELAY_DAYS = 3
MAX_PAYMENT_ATTEMPTS = 2

# S-2 D9 (review DD-5, our proposal's value, to be confirmed by Kundan Singh; not from an
# interview, Q-6): days after the latest resolve during which the submitter may reopen.
REOPEN_WINDOW_DAYS = 7


def _token_list(raw: str) -> frozenset[str]:
    """A comma-separated list; entries are stripped and empty entries dropped (S-6 D38)."""
    return frozenset(token.strip() for token in raw.split(",") if token.strip())


# S-6 D38 (FA-2): runtime settings, read from the environment. Deployment configuration, not
# interview-set values (docs/backend-design.md section 6).
# `stripe_test` (default) or `fake`; any other value stops the app from starting
# (checked in app.processor.configure_from_settings).
PROCESSOR = os.environ.get("COMMUNITYCONNECT_PROCESSOR", "stripe_test")
# Tokens the fake processor declines; used only with PROCESSOR = "fake".
FAKE_DECLINED_TOKENS = _token_list(
    os.environ.get("COMMUNITYCONNECT_FAKE_DECLINED_TOKENS", "pm_card_chargeDeclined"))
# Turns on POST /payment-runs and its `today` (S-6 D36): `true` or `1`; default off.
DEMO_MODE = os.environ.get("COMMUNITYCONNECT_DEMO_MODE", "").lower() in ("true", "1")

# S-19 D9: approved display boundaries, not an SLA or the reopen window.
ESTATE_REQUEST_AGE_BUCKET_DAYS = (7, 30)
