"""Load the CommunityConnect demo data into an EMPTY schema (backend plan task 9; FM-7-1).

Run from the repository root, with the database running and .env loaded:

    python scripts/load_demo_data.py      # or: make demo-data

People and communities follow the sample data in docs/requirements/backlog.md (the same ones the
tests use), plus R5, a resident of unit 14, so AC-18 (an ACH schedule) can be shown.
Communities, units, users and memberships are created with app/seed.py (S-1 D13, D17); requests
and schedules go through the API, so they pass the same checks as the page. The loader creates
no payments: runs are started from the page in demo mode (S-6 D36).

These are demonstration data choices, not business rules. Never run this against production.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:  # run as a script from the repository root
    sys.path.insert(0, str(ROOT))

from fastapi.testclient import TestClient  # noqa: E402

from app import seed, settings  # noqa: E402
from app.main import create_app  # noqa: E402

DUES_CENTS = 18500  # Mountain Ridge's monthly dues (sample data, S-6 D14, D30)
COMMUNITIES = {"MR": "Mountain Ridge", "PH": "Pine Hollow", "EC": "Elm Court"}
UNITS = {"MR": ["12", "20", "14"], "PH": ["3"], "EC": ["5"]}
USERS = ["R1", "R2", "R3", "R4", "R5", "M1", "M2", "B1"]
MEMBERSHIPS = [  # (user, community, role, unit label)
    ("R1", "MR", "resident", "12"),
    ("R3", "MR", "resident", "20"),
    ("R5", "MR", "resident", "14"),
    ("R2", "PH", "resident", "3"),
    ("R4", "EC", "resident", "5"),
    ("M1", "MR", "manager", None),
    ("M1", "PH", "manager", None),
    ("M2", "EC", "manager", None),
    ("B1", "MR", "board_member", None),
]
SCHEDULES = [  # (resident, method, token), all in Mountain Ridge on day 5
    ("R1", "debit", "pm_card_visa"),            # AC-19: charged once on the due day
    ("R3", "debit", "pm_card_chargeDeclined"),  # AC-22: declined, retried after the delay
    ("R5", "ach", "pm_ach_demo"),               # AC-18: ACH schedule shown, not charged (OQ2)
]


class NotEmpty(Exception):
    """The schema already has data; the loader adds nothing."""


def load() -> dict[str, int]:
    """Create the demo in settings.DATABASE_SCHEMA and return the user ids by name."""
    if not seed.schema_is_empty():
        raise NotEmpty(f"schema {settings.DATABASE_SCHEMA!r} is not empty; nothing was loaded")
    communities = {key: seed.create_community(name) for key, name in COMMUNITIES.items()}
    seed.set_dues(communities["MR"], DUES_CENTS)
    units = {(key, label): seed.create_unit(communities[key], label)
             for key, labels in UNITS.items() for label in labels}
    users = {name: seed.create_user() for name in USERS}
    for name, key, role, label in MEMBERSHIPS:
        seed.add_membership(users[name], communities[key], role,
                            units[(key, label)] if label else None)

    client = TestClient(create_app())

    def post(user: str, path: str, body: dict) -> dict:
        resp = client.post(path, headers={"X-User-Id": str(users[user])}, json=body)
        if resp.status_code != 201:
            raise RuntimeError(f"{user} POST {path}: {resp.status_code} {resp.text}")
        return resp.json()

    mr = communities["MR"]
    categories = settings.REQUEST_CATEGORIES
    leak = post("R1", f"/communities/{mr}/requests",
                {"category": categories[0], "description": "Kitchen sink leaks under the counter"})
    seed.set_request_status(leak["id"], "In progress")  # AC-6 (S-1 D13, D17 FA-4)
    post("R1", f"/communities/{mr}/requests",
         {"category": categories[-1], "description": "Gate keypad does not light up at night"})
    for name, method, token in SCHEDULES:
        post(name, f"/communities/{mr}/payment-schedules",
             {"method": method, "day_of_month": 5, "token": token})
    return users


def _table(users: dict[str, int]) -> str:
    rows = [("name", "user_id", "role", "community", "unit")]
    by_user: dict[str, list[tuple[str, str, str | None]]] = {}
    for name, key, role, label in MEMBERSHIPS:
        by_user.setdefault(name, []).append((role, COMMUNITIES[key], label))
    for name in USERS:
        entries = by_user[name]
        rows.append((name, str(users[name]), entries[0][0],
                     ", ".join(community for _, community, _ in entries),
                     entries[0][2] or "-"))
    widths = [max(len(row[i]) for row in rows) for i in range(5)]
    return "\n".join("  ".join(cell.ljust(w) for cell, w in zip(row, widths)).rstrip()
                     for row in rows)


def main(argv: list[str] | None = None) -> int:
    try:
        users = load()
    except NotEmpty as exc:
        print(exc, file=sys.stderr)
        return 1
    print(_table(users))
    print("\nSend a user's id as the X-User-Id header, or pick the user in the page at /app/.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
