"""Tests for scripts/export_openapi.py (backend-plan task 12, handout 2b).

Sources: docs/backend-design.md section 4 (the eight routes, plus the five S-2 routes added by
docs/design/S-2.md section 4 and D12; POST /payment-runs exists only
when DEMO_MODE is on, S-6 D36) and section 7 ("docs/openapi.json is exported after the last
contract change"; the typed models are published in the OpenAPI document; ScheduleOut has no
token, INV-8); docs/plans/backend-plan.md task 12 ("The file matches /openapi.json").
Expected values come from those documents, not from the implementation.
"""

import importlib.util
import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scripts" / "export_openapi.py"

# backend-design section 4: the eight contract routes (GET and POST share one path key),
# plus the five S-2 routes (S-2 section 4, D12; backend-design section 4 S-2 rows).
CONTRACT_PATHS = {
    "/admin/estate-summary": {"get"},
    "/communities/{community_id}/requests": {"get", "post"},
    "/requests/{request_id}": {"get"},
    "/communities/{community_id}/payment-schedules": {"post"},
    "/communities/{community_id}/payment-schedules/mine": {"get"},
    "/communities/{community_id}/payments": {"get"},
    "/payment-runs": {"post"},
    "/communities/{community_id}/units/{unit_id}/manual-payments": {"post"},
    "/communities/{community_id}/manager/requests": {"get"},
    "/requests/{request_id}/status": {"post"},
    "/requests/{request_id}/reopen": {"post"},
    "/requests/{request_id}/status-changes": {"get"},
    "/requests/{request_id}/follow-ups": {"post"},
}

# backend-design section 7: four request models and the four response models of section 4,
# plus S-2's StatusIn, ManagerRequestOut and StatusChangeOut (backend-design section 4).
MODEL_NAMES = {
    "RequestCountsOut",
    "RequestAgeBucketOut",
    "MonthlyPaidOut",
    "EstateTotalsOut",
    "EstateCommunityOut",
    "EstateSummaryOut",
    "RequestIn",
    "ScheduleIn",
    "ManualPaymentIn",
    "PaymentRunIn",
    "RequestOut",
    "ScheduleOut",
    "PaymentOut",
    "RunResultOut",
    "StatusIn",
    "ManagerRequestOut",
    "StatusChangeOut",
}

HTTP_METHODS = {"get", "put", "post", "delete", "options", "head", "patch", "trace"}


@pytest.fixture
def exporter(db_schema):
    """Load scripts/export_openapi.py as a module (task 12 interface)."""
    spec = importlib.util.spec_from_file_location("export_openapi", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_task12_build_has_exactly_the_contract_paths_and_methods(exporter):
    # backend-design section 4: thirteen routes (eight, plus S-2's five) on twelve path keys,
    # nothing else.
    doc = exporter.build()
    assert set(doc["paths"]) == set(CONTRACT_PATHS)
    for path, methods in CONTRACT_PATHS.items():
        assert set(doc["paths"][path]) & HTTP_METHODS == methods, path


@pytest.mark.parametrize("previous", [False, True])
def test_task12_build_includes_payment_runs_and_restores_demo_mode(exporter, monkeypatch, previous):
    # S-6 D36: /payment-runs exists only when DEMO_MODE is on, so the export turns it on for
    # the build and restores the previous value afterwards.
    from app import settings

    monkeypatch.setattr(settings, "DEMO_MODE", previous)
    doc = exporter.build()
    assert settings.DEMO_MODE is previous
    assert set(doc["paths"]["/payment-runs"]) & HTTP_METHODS == {"post"}


def test_task12_build_publishes_the_section7_models(exporter):
    # backend-design section 7: the typed models are published in the OpenAPI document.
    schemas = exporter.build()["components"]["schemas"]
    assert MODEL_NAMES <= set(schemas)


def test_inv8_exported_schedule_out_has_no_token(exporter):
    # INV-8, backend-design section 4: ScheduleOut = {id, unit_id, method, day_of_month, active}.
    schedule_out = exporter.build()["components"]["schemas"]["ScheduleOut"]
    assert "token" not in schedule_out["properties"]
    assert set(schedule_out["properties"]) == {"id", "unit_id", "method", "day_of_month", "active"}


def test_task12_render_is_stable_sorted_json_with_trailing_newline(exporter):
    # Task 12 interface: render(doc) == json.dumps(doc, indent=2, sort_keys=True) + "\n".
    doc = exporter.build()
    assert exporter.render(doc) == json.dumps(doc, indent=2, sort_keys=True) + "\n"


def test_task12_main_output_writes_the_rendered_document(exporter, tmp_path):
    # Handout 2b: the exported file is the API's OpenAPI document.
    out = tmp_path / "openapi.json"
    assert exporter.main(["--output", str(out)]) == 0
    text = out.read_text(encoding="utf-8")
    doc = exporter.build()
    assert json.loads(text) == doc
    assert text == json.dumps(doc, indent=2, sort_keys=True) + "\n"
    assert text == exporter.render(doc)
    assert text.endswith("}\n")


def test_task12_check_passes_on_current_file_and_does_not_write(exporter, tmp_path):
    out = tmp_path / "openapi.json"
    assert exporter.main(["--output", str(out)]) == 0
    before_text = out.read_bytes()
    before_mtime = out.stat().st_mtime_ns
    assert exporter.main(["--check", "--output", str(out)]) == 0
    assert out.read_bytes() == before_text
    assert out.stat().st_mtime_ns == before_mtime


def test_task12_check_fails_on_stale_file_and_does_not_write(exporter, tmp_path, capsys):
    out = tmp_path / "openapi.json"
    stale = exporter.build()
    del stale["paths"]["/requests/{request_id}"]
    stale_text = exporter.render(stale)
    out.write_text(stale_text, encoding="utf-8")
    before_mtime = out.stat().st_mtime_ns
    capsys.readouterr()
    assert exporter.main(["--check", "--output", str(out)]) == 1
    assert "out of date" in capsys.readouterr().err
    assert out.read_text(encoding="utf-8") == stale_text
    assert out.stat().st_mtime_ns == before_mtime


def test_task12_check_fails_on_missing_file_and_does_not_create_it(exporter, tmp_path, capsys):
    out = tmp_path / "openapi.json"
    capsys.readouterr()
    assert exporter.main(["--check", "--output", str(out)]) == 1
    assert "out of date" in capsys.readouterr().err
    assert not out.exists()


def test_task12_default_output_is_docs_openapi_json(exporter):
    # backend-design section 7: the exported file is docs/openapi.json.
    assert Path(exporter.DEFAULT_OUTPUT).parts[-2:] == Path("docs", "openapi.json").parts


def test_task12_build_matches_served_openapi_json_in_demo_mode(exporter, monkeypatch):
    # backend-plan task 12 check: "The file matches /openapi.json" (served with DEMO_MODE on,
    # S-6 D36, so the served document has /payment-runs too).
    from app import settings
    from app.main import create_app

    monkeypatch.setattr(settings, "DEMO_MODE", True)
    served = TestClient(create_app()).get("/openapi.json")
    assert served.status_code == 200
    assert exporter.build() == served.json()
