"""Allure labels for the backend tests (loaded only by `make report`, with `-p tests.allure_labels`).

Groups the Allure report the way the project is traced (docs/requirements/traceability.md):
- feature: the story or area, from the test file;
- story: each AC ID in the test's name (for example test_ac40_... becomes AC-40);
- tag: each INV ID in the test's name, and the test layer (acceptance, api, unit).

It only adds labels. It never changes which tests run or what they check, and a normal
`python -m pytest` run does not load it.
"""

import re

import pytest

_FEATURES = {
    "test_s1_": "S-1 Maintenance requests",
    "test_s2_": "S-2 Manager updates request status",
    "test_s6_": "S-6 Scheduled dues payment",
    "test_contract_errors": "API contract errors",
    "test_spec_layer": "API spec layer",
    "test_manual_payment": "S-6 Scheduled dues payment",
    "test_run_lock": "S-6 Scheduled dues payment",
    "test_access": "Access rules",
    "test_models": "Typed models",
    "test_openapi": "OpenAPI",
    "test_export_openapi": "OpenAPI",
    "test_seed": "Demo data",
    "test_load_demo_data": "Demo data",
    "test_static": "Page hosting",
    "test_runtime_settings": "Runtime settings",
    "test_api_properties": "Property-based tests",
}

_AC = re.compile(r"(?<![a-z])ac[_-]?(\d+)", re.IGNORECASE)
_INV = re.compile(r"(?<![a-z])inv[_-]?(\d+)", re.IGNORECASE)


def _label(kind, *values):
    return pytest.mark.allure_label(*values, label_type=kind)


def _feature(filename):
    for prefix, feature in _FEATURES.items():
        if filename.startswith(prefix):
            return feature
    return "Other"


def _layer(path):
    if "/acceptance/" in path:
        return "acceptance"
    if "/api/" in path:
        return "api"
    return "unit and integration"


def pytest_collection_modifyitems(items):
    for item in items:
        path = item.nodeid.split("::")[0]
        name = item.name
        item.add_marker(_label("feature", _feature(path.rsplit("/", 1)[-1])))
        item.add_marker(_label("parentSuite", _layer("/" + path)))
        acs = sorted({f"AC-{n}" for n in _AC.findall(name)}, key=lambda s: int(s[3:]))
        if acs:
            item.add_marker(_label("story", *acs))
        invs = sorted({f"INV-{n}" for n in _INV.findall(name)}, key=lambda s: int(s[4:]))
        if invs:
            item.add_marker(_label("tag", *invs))
