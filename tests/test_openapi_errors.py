"""The published OpenAPI document gives the contract's error shape and error statuses
(handout 5c, contract check finding 3).

Sources (expected values come from these, not from the implementation):
- docs/backend-design.md section 3: every error body is {"detail": "<message>"}, a string,
  including 422 framework validation errors.
- docs/backend-design.md section 4: the error statuses of each of the eight routes.
- docs/backend-design.md section 7: the models are published in the OpenAPI document.
- docs/design/S-6.md D9: `month` is required and must be YYYY-MM with month 01 to 12,
  otherwise 422 "Invalid month". D36: POST /payment-runs exists only when DEMO_MODE is on.
"""

import pytest
from fastapi.testclient import TestClient

ERROR_REF = "#/components/schemas/ErrorOut"
MONTH_PATTERN = "^[0-9]{4}-(0[1-9]|1[0-2])$"

# backend-design section 4: the non-2xx statuses of each operation.
ERROR_STATUSES = {
    ("post", "/communities/{community_id}/requests"): {"401", "404", "422"},
    ("get", "/communities/{community_id}/requests"): {"401", "404"},
    ("get", "/requests/{request_id}"): {"401", "404"},
    ("post", "/communities/{community_id}/payment-schedules"): {"401", "404", "409", "422"},
    ("get", "/communities/{community_id}/payment-schedules/mine"): {"401", "404"},
    ("get", "/communities/{community_id}/payments"): {"401", "404", "422"},
    ("post", "/payment-runs"): {"401", "404", "409", "422", "500"},
    ("post", "/communities/{community_id}/units/{unit_id}/manual-payments"):
        {"401", "404", "409", "422"},
}


@pytest.fixture
def spec(db_schema, monkeypatch):
    """The OpenAPI document served at /openapi.json, with DEMO_MODE on (S-6 D36) so that
    POST /payment-runs is included."""
    from app import settings

    monkeypatch.setattr(settings, "DEMO_MODE", True)
    from app.main import create_app

    client = TestClient(create_app())
    resp = client.get("/openapi.json")
    assert resp.status_code == 200
    return resp.json()


def _operation(spec, method, path):
    return spec["paths"][path][method]


def test_section3_error_out_schema_is_detail_string_required(spec):  # backend-design §3, §7
    error_out = spec["components"]["schemas"]["ErrorOut"]
    assert set(error_out["properties"]) == {"detail"}
    assert error_out["properties"]["detail"]["type"] == "string"
    assert error_out["required"] == ["detail"]


def test_section3_default_validation_error_schemas_are_not_published(spec):  # backend-design §3
    # FastAPI's default 422 body has `detail` as a list, which contradicts section 3.
    schemas = spec["components"]["schemas"]
    assert "HTTPValidationError" not in schemas
    assert "ValidationError" not in schemas


@pytest.mark.parametrize("method, path", sorted(ERROR_STATUSES))
def test_section4_error_statuses_per_operation(spec, method, path):  # backend-design §4
    responses = _operation(spec, method, path)["responses"]
    errors = {code for code in responses if not code.startswith("2")}
    assert errors == ERROR_STATUSES[(method, path)]


@pytest.mark.parametrize("method, path", sorted(ERROR_STATUSES))
def test_section3_every_error_response_uses_error_out(spec, method, path):  # backend-design §3
    responses = _operation(spec, method, path)["responses"]
    for code in ERROR_STATUSES[(method, path)]:
        schema = responses[code]["content"]["application/json"]["schema"]
        assert schema == {"$ref": ERROR_REF}, code


def test_d9_month_query_parameter_is_required_string_with_pattern(spec):  # S-6 D9
    operation = _operation(spec, "get", "/communities/{community_id}/payments")
    months = [p for p in operation["parameters"] if p["name"] == "month"]
    assert len(months) == 1
    month = months[0]
    assert month["in"] == "query"
    assert month["required"] is True
    assert month["schema"]["type"] == "string"
    assert month["schema"]["pattern"] == MONTH_PATTERN
    assert "anyOf" not in month["schema"]  # not nullable


def test_d9_runtime_missing_month_is_422_invalid_month(world):  # S-6 D9, backend-design §3
    resp = world.get(f"/communities/{world.communities['MR']}/payments", "M1")
    assert resp.status_code == 422
    assert resp.json() == {"detail": "Invalid month"}


def test_d9_runtime_malformed_month_is_422_invalid_month(world):  # S-6 D9, backend-design §3
    resp = world.get(f"/communities/{world.communities['MR']}/payments?month=2026-13", "M1")
    assert resp.status_code == 422
    assert resp.json() == {"detail": "Invalid month"}
