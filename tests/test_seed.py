"""Unit tests for app/seed.py::set_request_status (S-1 D13, D17, FA-4; AC-6).

Sources: docs/design/S-1.md D13 and D17 (FA-4), §4 RequestOut, §5 Request.status,
D21 (405 for an unsupported method), and AC-6 in docs/requirements/backlog.md.
Expected values come from those documents only, never from app/ code.

D17 (FA-4): set_request_status(request_id: int, status: str) -> None raises ValueError for
an unknown request id or a status other than Open, In progress or Resolved.
D13 (FA-4): the demo-data loader uses it to show AC-6; the API still exposes no status change.
"""

import pytest

from app import seed


VALID_STATUSES = ["Open", "In progress", "Resolved"]  # S-1 §4 RequestOut, §5 Request.status

INVALID_STATUSES = [  # S-1 D17 (FA-4): exact values only
    "",
    "open",
    "OPEN",
    "in progress",
    "In Progress",
    "Closed",
    "Resolved ",
    " Open",
    "Pending",
]


def _new_request(world, user="R1", community="MR", description="Kitchen sink leaks"):
    resp = world.submit(user, community, description=description)
    assert resp.status_code == 201
    body = resp.json()
    assert body["status"] == "Open"  # S-1 R4, §5: Open when created
    return body["id"]


def _status(world, request_id, user="R1"):
    resp = world.get(f"/requests/{request_id}", user)
    assert resp.status_code == 200
    return resp.json()["status"]


@pytest.mark.parametrize("status", VALID_STATUSES)
def test_s1_d17_fa4_set_request_status_sets_each_valid_status(world, status):
    # S-1 D17 (FA-4): each of Open, In progress, Resolved is accepted, returns None,
    # and GET /requests/{id} then shows exactly that status (S-1 §4 RequestOut).
    request_id = _new_request(world)
    result = seed.set_request_status(request_id, status)
    assert result is None
    assert _status(world, request_id) == status


def test_ac6_s1_d13_fa4_in_progress_shown_in_get_and_list(world):
    # AC-6 via S-1 D13 (FA-4): R1's request has status In progress, R1 opens it and sees
    # In progress; R1's list for Mountain Ridge shows the same.
    request_id = _new_request(world)
    assert _status(world, request_id) == "Open"

    seed.set_request_status(request_id, "In progress")

    resp = world.get(f"/requests/{request_id}", "R1")
    assert resp.status_code == 200
    assert resp.json()["id"] == request_id
    assert resp.json()["status"] == "In progress"

    listed = world.list_requests("R1", "MR")
    assert listed.status_code == 200
    rows = [r for r in listed.json() if r["id"] == request_id]
    assert len(rows) == 1
    assert rows[0]["status"] == "In progress"


@pytest.mark.parametrize("status", INVALID_STATUSES)
def test_s1_d17_fa4_invalid_status_raises_value_error_and_leaves_status(world, status):
    # S-1 D17 (FA-4): a status other than exactly Open, In progress or Resolved raises
    # ValueError; the request keeps its status Open.
    request_id = _new_request(world)
    with pytest.raises(ValueError):
        seed.set_request_status(request_id, status)
    assert _status(world, request_id) == "Open"


def test_s1_d17_fa4_unknown_request_id_raises_value_error(world):
    # S-1 D17 (FA-4): an unknown request id raises ValueError; existing requests are unchanged.
    request_id = _new_request(world)
    unknown_id = request_id + 1_000_000
    with pytest.raises(ValueError):
        seed.set_request_status(unknown_id, "In progress")
    assert _status(world, request_id) == "Open"


def test_s1_d17_fa4_only_target_request_changes(world):
    # S-1 D17 (FA-4): setting one request's status leaves another request of R1 Open.
    first = _new_request(world, description="Kitchen sink leaks")
    second = _new_request(world, description="Porch light is out")

    seed.set_request_status(first, "Resolved")

    assert _status(world, first) == "Resolved"
    assert _status(world, second) == "Open"


@pytest.mark.parametrize("method", ["PATCH", "PUT"])
def test_s1_d13_fa4_d21_api_exposes_no_status_change(world, method):
    # S-1 D13 (FA-4): the API still exposes no status change (S-2).
    # S-1 D21: an unsupported method gets 405 {"detail": "Method Not Allowed"}.
    request_id = _new_request(world)
    resp = world.client.request(
        method,
        f"/requests/{request_id}",
        headers=world.h("R1"),
        json={"status": "In progress"},
    )
    assert resp.status_code == 405
    assert resp.json() == {"detail": "Method Not Allowed"}
    assert _status(world, request_id) == "Open"
