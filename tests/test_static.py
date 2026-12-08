"""Tests for serving the built page at /app/ (final-milestone task 10).

Sources: docs/adr/0005-react-vite-page-served-by-fastapi.md (FastAPI serves web/dist at /app/,
no route at /); docs/design/S-1.md FA-1 and D21 (the page's built files are served by the same
app under /app/; every path outside /app/ keeps the 404 rule; no catch-all page route; unknown
path -> 404 {"detail": "Not found"}); docs/backend-design.md section 3 (every error has the body
{"detail": "<message>"}) and section 4, last row (any other path -> 404 "Not found").

Interface agreed for the task: `app.main.WEB_DIST` is a pathlib.Path; tests set it before
calling `create_app()`, which mounts it at /app only if WEB_DIST / "index.html" exists.
"""

import pytest
from fastapi.testclient import TestClient

INDEX_MARKER = "cc-static-test-index-marker-7f3a9c"
JS_MARKER = "cc_static_test_js_marker_4b81d2"
NOT_FOUND = {"detail": "Not found"}


def _fake_dist(root):
    dist = root / "dist"
    (dist / "assets").mkdir(parents=True)
    (dist / "index.html").write_text(
        f"<!doctype html><html><head><title>CommunityConnect</title></head>"
        f"<body><div id=\"root\">{INDEX_MARKER}</div>"
        f"<script type=\"module\" src=\"/app/assets/app.js\"></script></body></html>",
        encoding="utf-8",
    )
    (dist / "assets" / "app.js").write_text(
        f'console.log("{JS_MARKER}");\n', encoding="utf-8"
    )
    return dist


def _client(monkeypatch, web_dist):
    import app.main

    monkeypatch.setattr(app.main, "WEB_DIST", web_dist)
    return TestClient(app.main.create_app())


@pytest.fixture
def page_client(db_schema, monkeypatch, tmp_path):
    """A client for an app whose WEB_DIST holds a built page."""
    return _client(monkeypatch, _fake_dist(tmp_path))


@pytest.fixture
def no_page_client(db_schema, monkeypatch, tmp_path):
    """A client for an app whose WEB_DIST is an empty directory (no index.html)."""
    empty = tmp_path / "empty-dist"
    empty.mkdir()
    return _client(monkeypatch, empty)


# ADR-0005 / S-1 D21 FA-1: the page's index is served at /app/.
def test_adr0005_fa1_app_root_serves_index_html(page_client):
    r = page_client.get("/app/")
    assert r.status_code == 200
    assert r.headers["content-type"].startswith("text/html")
    assert INDEX_MARKER in r.text


# ADR-0005 / S-1 D21 FA-1: built assets are served under /app/.
def test_adr0005_fa1_app_serves_built_asset(page_client):
    r = page_client.get("/app/assets/app.js")
    assert r.status_code == 200
    assert "javascript" in r.headers["content-type"]
    assert JS_MARKER in r.text


# ADR-0005 / S-1 D21 FA-1, backend-design section 3: a missing file under /app/ is a 404
# with the one error shape.
def test_adr0005_fa1_missing_file_under_app_is_not_found(page_client):
    r = page_client.get("/app/no-such-file.js")
    assert r.status_code == 404
    assert r.json() == NOT_FOUND


# ADR-0005 ("no route at /") / S-1 D21 FA-1 ("no catch-all page route"): the root is not the page.
def test_adr0005_fa1_root_path_is_not_found(page_client):
    r = page_client.get("/")
    assert r.status_code == 404
    assert r.json() == NOT_FOUND


# ADR-0005 / S-1 D21 FA-1: the page's files are only under /app/, not at the root.
def test_adr0005_fa1_index_html_outside_app_is_not_found(page_client):
    r = page_client.get("/index.html")
    assert r.status_code == 404
    assert r.json() == NOT_FOUND


# ADR-0005 / S-1 D21 FA-1: assets are only under /app/, not at the root.
def test_adr0005_fa1_assets_outside_app_are_not_found(page_client):
    r = page_client.get("/assets/app.js")
    assert r.status_code == 404
    assert r.json() == NOT_FOUND


# ADR-0005 / S-1 D21 FA-1 and S-1 D1: the mount does not shadow the API; a call without
# X-User-Id still gets 401 "Unknown user".
def test_adr0005_fa1_s1_d1_api_still_answers_with_page_mounted(page_client):
    r = page_client.get("/communities/1/requests")
    assert r.status_code == 401
    assert r.json() == {"detail": "Unknown user"}


# ADR-0005 / S-1 D21 FA-1: without a built page nothing is served at /app/; the 404 rule applies.
def test_adr0005_fa1_no_dist_app_root_is_not_found(no_page_client):
    r = no_page_client.get("/app/")
    assert r.status_code == 404
    assert r.json() == NOT_FOUND


# ADR-0005 / S-1 D21 FA-1, backend-design section 4: the page is not an API route, so no
# /app path appears in the OpenAPI document.
def test_adr0005_fa1_app_paths_not_in_openapi(page_client):
    r = page_client.get("/openapi.json")
    assert r.status_code == 200
    paths = r.json()["paths"]
    assert [p for p in paths if p.startswith("/app")] == []
