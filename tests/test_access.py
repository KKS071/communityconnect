"""Unit tests for the access helpers in app/access.py (backend-plan task 5).

Expected values come only from docs/backend-design.md section 2 (INV-2, INV-16, INV-17),
docs/design/S-6.md D8, D23, D36 step 2, D37 steps 3-4 and section 8 OQ4,
docs/decisions/CD-001 (CD-1 option A: any manager of any community may start a run),
and S-1 R2/D3 (a hidden record is refused exactly like a missing one).

World data (tests/conftest.py): MR, PH, EC; units MR-12, MR-20, MR-14, PH-3, EC-5;
R1 resident of MR-12, R3 of MR-20, R2 of PH-3, R4 of EC-5; M1 manager of MR and PH;
M2 manager of EC; B1 board_member of MR; ADMIN admin of MR; NOBODY has no membership.
"""

import pytest

from app import access, db


def _missing_id(world):
    """An id larger than every id in the world, so no row has it."""
    ids = (
        list(world.users.values())
        + list(world.communities.values())
        + list(world.units.values())
    )
    return max(ids) + 100000


def _assert_not_found(fn, *args):
    """INV-2, S-1 R2/D3: every refusal is exactly access.NotFound."""
    with pytest.raises(access.NotFound) as excinfo:
        fn(*args)
    assert type(excinfo.value) is access.NotFound


# --- require_manager: INV-17, S-6 D37 step 3 ---------------------------------------------


@pytest.mark.parametrize("user,community", [("M1", "MR"), ("M1", "PH"), ("M2", "EC")])
def test_inv17_d37_step3_require_manager_returns_membership_of_manager(world, user, community):
    # INV-17 / S-6 D37 step 3: the caller holds the manager role in community_id.
    uid = world.users[user]
    cid = world.communities[community]
    with db.connect() as conn:
        row = access.require_manager(conn, uid, cid)
    assert row["role"] == "manager"
    assert row["user_id"] == uid
    assert row["community_id"] == cid


@pytest.mark.parametrize(
    "user,community",
    [
        ("M1", "EC"),      # manager elsewhere, not in EC (D23: other communities do not count)
        ("M2", "MR"),      # manager of EC only
        ("R1", "MR"),      # resident (D37 step 3)
        ("B1", "MR"),      # board member (D37 step 3, D8, OQ4)
        ("ADMIN", "MR"),   # admin (D37 step 3, D8)
        ("NOBODY", "MR"),  # non-member (D37 step 3, D8)
    ],
)
def test_inv17_inv2_d37_step3_require_manager_refuses_non_manager(world, user, community):
    # INV-17 / S-6 D37 step 3; INV-2: refused with NotFound, as a missing record.
    with db.connect() as conn:
        _assert_not_found(
            access.require_manager, conn, world.users[user], world.communities[community]
        )


def test_inv17_inv2_d37_step3_require_manager_missing_community(world):
    # INV-17 / D37 steps 2-3; INV-2: a missing community is refused like a hidden one.
    with db.connect() as conn:
        _assert_not_found(access.require_manager, conn, world.users["M1"], _missing_id(world))


def test_inv17_inv2_d37_step3_require_manager_unknown_user(world):
    # INV-17 / D37 step 3; INV-2: an unknown user id holds no role anywhere.
    with db.connect() as conn:
        _assert_not_found(
            access.require_manager, conn, _missing_id(world), world.communities["MR"]
        )


# --- require_any_manager: S-6 D36 step 2, CD-001 CD-1 option A ---------------------------


@pytest.mark.parametrize("user", ["M1", "M2"])
def test_d36_step2_cd1a_require_any_manager_passes_for_manager(world, user):
    # S-6 D36 step 2 / CD-1 option A: a manager of at least one community may start a run.
    with db.connect() as conn:
        assert access.require_any_manager(conn, world.users[user]) is None


@pytest.mark.parametrize("user", ["R1", "R2", "B1", "ADMIN", "NOBODY"])
def test_d36_step2_inv2_require_any_manager_refuses_non_manager(world, user):
    # S-6 D36 step 2; INV-2: no manager role anywhere -> NotFound.
    with db.connect() as conn:
        _assert_not_found(access.require_any_manager, conn, world.users[user])


def test_d36_step2_inv2_require_any_manager_unknown_user(world):
    # S-6 D36 step 2; INV-2: an unknown user id is refused the same way.
    with db.connect() as conn:
        _assert_not_found(access.require_any_manager, conn, _missing_id(world))


# --- require_unit_in_community: INV-17, S-6 D37 step 4 -----------------------------------


@pytest.mark.parametrize(
    "community,unit",
    [("MR", "MR-12"), ("MR", "MR-20"), ("PH", "PH-3"), ("EC", "EC-5")],
)
def test_inv17_d37_step4_unit_in_community_passes(world, community, unit):
    # INV-17 / S-6 D37 step 4: the unit belongs to community_id.
    with db.connect() as conn:
        assert (
            access.require_unit_in_community(
                conn, world.units[unit], world.communities[community]
            )
            is None
        )


@pytest.mark.parametrize(
    "community,unit",
    [("MR", "PH-3"), ("PH", "MR-12"), ("MR", "EC-5"), ("EC", "MR-12")],
)
def test_inv17_inv2_d37_step4_unit_of_other_community_refused(world, community, unit):
    # INV-17 / S-6 D37 step 4; INV-2: a unit of another community is refused as missing.
    with db.connect() as conn:
        _assert_not_found(
            access.require_unit_in_community,
            conn,
            world.units[unit],
            world.communities[community],
        )


def test_inv17_inv2_d37_step4_missing_unit_refused(world):
    # INV-17 / S-6 D37 steps 2 and 4; INV-2: a missing unit in MR -> NotFound.
    with db.connect() as conn:
        _assert_not_found(
            access.require_unit_in_community,
            conn,
            _missing_id(world),
            world.communities["MR"],
        )


def test_inv17_inv2_d37_step4_missing_community_refused(world):
    # INV-17 / S-6 D37 steps 2 and 4; INV-2: MR-12 with a missing community -> NotFound.
    with db.connect() as conn:
        _assert_not_found(
            access.require_unit_in_community,
            conn,
            world.units["MR-12"],
            _missing_id(world),
        )


# --- require_payment_viewer unchanged: INV-16, S-6 D8, D23, OQ4 --------------------------


def test_inv16_d8_payment_viewer_resident_gets_own_unit(world):
    # INV-16 / S-6 D8: a resident sees their own unit (R1 -> MR-12).
    with db.connect() as conn:
        unit_id = access.require_payment_viewer(
            conn, world.users["R1"], world.communities["MR"]
        )
    assert unit_id == world.units["MR-12"]


def test_inv16_d8_d23_payment_viewer_manager_gets_none(world):
    # INV-16 / S-6 D8, D23: a manager of the community sees every unit (no unit filter).
    with db.connect() as conn:
        assert (
            access.require_payment_viewer(conn, world.users["M1"], world.communities["MR"])
            is None
        )


@pytest.mark.parametrize(
    "user",
    [
        "B1",      # board member: S-6 D8, OQ4 (board-wide visibility deferred)
        "ADMIN",   # admin: S-6 D8
        "NOBODY",  # non-member: S-6 D8
        "R2",      # resident of another community (PH): not a member of MR
    ],
)
def test_inv16_inv2_d8_oq4_payment_viewer_refuses_others(world, user):
    # INV-16 / S-6 D8, OQ4; INV-2: everyone else gets NotFound.
    with db.connect() as conn:
        _assert_not_found(
            access.require_payment_viewer, conn, world.users[user], world.communities["MR"]
        )
