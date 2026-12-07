"""S-1 API acceptance tests, AC-1 to AC-6 (FINAL-07, handout 4b).

Through HTTP only; AC-6 sets a status with tests/helpers.py::set_status because the API exposes
no status change (S-1 D13). Expected values come from docs/requirements/backlog.md (S-1) and
docs/design/S-1.md sections 4 to 8. These tests use the plain `world` fixture: S-1 does not use
DEMO_MODE, the fake processor or the S-6 clock.
"""

import re
from datetime import datetime, timezone

import pytest

from tests.api.conftest import (
    CREATED_AT_RE, REQUEST_OUT_FIELDS, assert_error, requests_path,
)
from tests.helpers import count_requests, set_status

AC1_BODY = {"category": "Plumbing", "description": "Kitchen sink leaks"}  # AC-1 wording


def _today_utc():
    return datetime.now(timezone.utc).date().isoformat()


# AC-1; S-1 section 4 (201 RequestOut), R4, D5, D20, D21 (no Location header)
def test_ac1_resident_submits_request_shown_as_open_api(world):
    from app import settings

    assert "Plumbing" in settings.REQUEST_CATEGORIES  # AC-1 names the category "Plumbing"
    before = _today_utc()
    resp = world.post(requests_path(world), "R1", json=AC1_BODY)
    after = _today_utc()

    assert resp.status_code == 201
    assert "location" not in resp.headers  # S-1 D21
    created = resp.json()
    assert set(created) == REQUEST_OUT_FIELDS
    assert isinstance(created["id"], int) and created["id"] >= 1
    assert created["community_id"] == world.communities["MR"]
    assert created["unit_id"] == world.units["MR-12"]  # D20: from R1's membership
    assert created["category"] == "Plumbing"
    assert created["description"] == "Kitchen sink leaks"
    assert created["status"] == "Open"
    assert re.fullmatch(CREATED_AT_RE, created["created_at"])
    assert created["created_at"][:10] in {before, after}  # "today's date" in UTC (D5)

    listed = world.list_requests("R1", "MR")
    assert listed.status_code == 200
    assert listed.json() == [created]  # D21: the 201 body is the RequestOut that GET returns

    detail = world.get(f"/requests/{created['id']}", "R1")
    assert detail.status_code == 200
    assert detail.json() == created


# AC-1; S-1 R4 (the new request appears first), D11 (newest first, then id descending)
def test_ac1_new_request_listed_first_api(world):
    first = world.post(requests_path(world), "R1", json=AC1_BODY).json()
    second = world.post(requests_path(world), "R1",
                        json={"category": "Plumbing", "description": "Bathroom tap drips"}).json()
    listed = world.list_requests("R1", "MR")
    assert listed.status_code == 200
    assert [r["id"] for r in listed.json()] == [second["id"], first["id"]]


# AC-2; S-1 R5, D9, D15 ("Description is required" when blank after str.strip())
@pytest.mark.parametrize("description", ["", "   ", " \t\n "])
def test_ac2_blank_description_rejected_and_list_unchanged_api(world, description):
    existing = world.post(requests_path(world), "R1", json=AC1_BODY).json()
    list_before = world.list_requests("R1", "MR").json()
    total_before = count_requests()

    resp = world.post(requests_path(world), "R1",
                      json={"category": "Plumbing", "description": description})

    assert_error(resp, 422, "Description is required")
    assert world.list_requests("R1", "MR").json() == list_before == [existing]
    assert count_requests() == total_before  # R5


# AC-3; S-1 R1, D2 (R2 of Pine Hollow does not see R1's Mountain Ridge request)
def test_ac3_other_community_resident_does_not_see_request_api(world):
    r1_request = world.post(requests_path(world), "R1", json=AC1_BODY).json()
    assert r1_request["status"] == "Open"

    listed = world.list_requests("R2", "PH")
    assert listed.status_code == 200
    assert listed.json() == []  # D20: a resident with no requests gets 200 []
    # R2 is not a resident of Mountain Ridge, so its list is hidden (R2, D10)
    assert_error(world.list_requests("R2", "MR"), 404, "Not found")


# AC-4; S-1 R2, D3 ("Not found" and none of the request's details)
def test_ac4_other_community_direct_id_returns_not_found_api(world):
    r1_request = world.post(requests_path(world), "R1", json=AC1_BODY).json()

    resp = world.get(f"/requests/{r1_request['id']}", "R2")

    assert_error(resp, 404, "Not found")
    assert "Kitchen sink leaks" not in resp.text
    assert "Plumbing" not in resp.text


# AC-5; S-1 R1, D2 (neighbor R3 of unit 20 does not see R1's request)
def test_ac5_neighbor_in_same_community_does_not_see_request_api(world):
    r1_request = world.post(requests_path(world), "R1", json=AC1_BODY).json()
    assert r1_request["status"] == "Open"

    listed = world.list_requests("R3", "MR")
    assert listed.status_code == 200
    assert listed.json() == []
    assert_error(world.get(f"/requests/{r1_request['id']}", "R3"), 404, "Not found")


# AC-6; S-1 D13 (status set with tests/helpers.py::set_status)
def test_ac6_resident_sees_in_progress_status_api(world):
    r1_request = world.post(requests_path(world), "R1", json=AC1_BODY).json()
    set_status(r1_request["id"], "In progress")

    detail = world.get(f"/requests/{r1_request['id']}", "R1")
    assert detail.status_code == 200
    assert detail.json() == {**r1_request, "status": "In progress"}

    listed = world.list_requests("R1", "MR")
    assert listed.status_code == 200
    assert [r["status"] for r in listed.json()] == ["In progress"]
