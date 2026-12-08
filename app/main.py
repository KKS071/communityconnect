"""CommunityConnect API service: S-1 maintenance requests (docs/design/S-1.md) and the
S-6 payment schedule and payment history endpoints (docs/design/S-6.md).

Spec layer (docs/backend-design.md sections 3, 5 and 7; ADR 0004): request bodies are typed
models in app/models.py, validated inside a dependency that runs after the caller (401), the
path ids and the membership check (404), so the S-1 D6 order holds. Responses are typed
models, so the stored token is never returned (INV-8)."""

import re
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from fastapi import Depends, FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.openapi.utils import get_openapi
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import ValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from app import clock, db, events, models, payments, processor, settings
from app.access import (NotFound, estate_resident_counts, require_admin_anywhere, require_any_manager, require_manager, require_payment_viewer,
                        require_request_viewer, require_resident, require_submitter,
                        require_unit_in_community)
from app.auth import current_user

_ID = re.compile(r"[1-9][0-9]*")
# The built page (ADR 0005; S-1 FA-1, D21): served at /app/ only when web/dist has been built.
WEB_DIST = Path(__file__).resolve().parents[1] / "web" / "dist"
_MAX_ID = 9223372036854775807

# Every model published under components.schemas (backend-design section 7), including those
# used by the routes of tasks 6 and 7.
_PUBLISHED_MODELS = (
    models.RequestIn, models.ScheduleIn, models.ManualPaymentIn, models.PaymentRunIn,
    models.RequestOut, models.ScheduleOut, models.PaymentOut, models.RunResultOut,
    models.ErrorOut, models.StatusIn, models.ManagerRequestOut, models.StatusChangeOut,
    models.RequestCountsOut, models.RequestAgeBucketOut, models.MonthlyPaidOut,
    models.EstateTotalsOut, models.EstateCommunityOut, models.EstateSummaryOut,
)

# The error statuses each route can return (backend-design section 4), published in the OpenAPI
# document with the section 3 body {"detail": "<message>"} (contract check 5c, finding 3).
_ERROR_STATUSES = {
    ("get", "/admin/estate-summary"): ("401", "404", "500"),
    ("post", "/communities/{community_id}/requests"): ("401", "404", "422"),
    ("get", "/communities/{community_id}/requests"): ("401", "404"),
    ("get", "/requests/{request_id}"): ("401", "404"),
    ("post", "/communities/{community_id}/payment-schedules"): ("401", "404", "409", "422"),
    ("get", "/communities/{community_id}/payment-schedules/mine"): ("401", "404"),
    ("get", "/communities/{community_id}/payments"): ("401", "404", "422"),
    ("post", "/payment-runs"): ("401", "404", "409", "422", "500"),
    ("post", "/communities/{community_id}/units/{unit_id}/manual-payments"):
        ("401", "404", "409", "422"),
    # S-2 (docs/design/S-2.md §4)
    ("get", "/communities/{community_id}/manager/requests"): ("401", "404"),
    ("post", "/requests/{request_id}/status"): ("401", "404", "409", "422"),
    ("post", "/requests/{request_id}/reopen"): ("401", "404", "409"),
    ("post", "/requests/{request_id}/follow-ups"): ("401", "404", "409", "422"),
    ("get", "/requests/{request_id}/status-changes"): ("401", "404"),
}

# S-2 D3: the order of the statuses, for "Status cannot move back".
_STATUS_RANK = {"Open": 0, "In progress": 1, "Resolved": 2}
_ERROR_DESCRIPTIONS = {
    "401": "Unknown user", "404": "Not found", "409": "Conflict with the current state",
    "422": "Invalid request", "500": "Internal server error",
}


class Invalid(Exception):
    """A 422 with a fixed message (S-1 section 4)."""

    def __init__(self, message: str):
        self.message = message


def _parse_id(raw: str) -> int:
    """Path ids (D14): anything else is 404 "Not found"."""
    if _ID.fullmatch(raw) and int(raw) <= _MAX_ID:
        return int(raw)
    raise NotFound()


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")  # D5


# ----------------------------------------------------------------- ordered dependencies (§5)


def community_resident(community_id: str, user: int = Depends(current_user)) -> dict:
    """Steps 1 to 3: the caller (401, resolved first as a sub-dependency), the path id (404),
    then the resident membership (404; S-1 R3, D10; S-6 D7). Returns the membership row."""
    cid = _parse_id(community_id)
    with db.connect() as conn:
        return require_resident(conn, user, cid)


def any_manager(user: int = Depends(current_user)) -> int:
    """S-6 D36 steps 1 and 2: the caller (401), then a manager in at least one community (404;
    CD-001 CD-1 option A)."""
    with db.connect() as conn:
        require_any_manager(conn, user)
    return user


def community_manager_unit(community_id: str, unit_id: str,
                           user: int = Depends(current_user)) -> dict:
    """S-6 D37 steps 1 to 4: the caller (401), the path ids (404), a manager of the community
    (404), and the unit in that community (404). Returns the parsed ids."""
    cid, uid = _parse_id(community_id), _parse_id(unit_id)
    with db.connect() as conn:
        require_manager(conn, user, cid)
        require_unit_in_community(conn, uid, cid)
    return {"community_id": cid, "unit_id": uid}


# ------------------------------------------------------------ S-2 ordered dependencies (§5)


def _the_request(conn, request_id: str) -> dict:
    """Step 2 and the first part of step 3 for /requests/{request_id}/...: a valid id of an
    existing request, otherwise 404 (S-1 D14, INV-2)."""
    row = conn.execute("SELECT * FROM requests WHERE id = %s", (_parse_id(request_id),)).fetchone()
    if row is None:
        raise NotFound()
    return row


def community_manager(community_id: str, user: int = Depends(current_user)) -> int:
    """S-2 manager list: the caller (401), the path id (404), a manager of the community (404)."""
    cid = _parse_id(community_id)
    with db.connect() as conn:
        require_manager(conn, user, cid)
    return cid


def request_manager(request_id: str, user: int = Depends(current_user)) -> dict:
    """S-2 R1, INV-18: a manager of the request's community; everyone else 404."""
    with db.connect() as conn:
        row = _the_request(conn, request_id)
        require_manager(conn, user, row["community_id"])
    return {"request": row, "user": user}


def request_submitter(request_id: str, user: int = Depends(current_user)) -> dict:
    """S-2 R4, INV-21: the submitter, still a resident of the request's community; else 404."""
    with db.connect() as conn:
        row = _the_request(conn, request_id)
        require_submitter(conn, user, row)
    return {"request": row, "user": user}


def request_viewer(request_id: str, user: int = Depends(current_user)) -> dict:
    """S-2 D7: a manager of the request's community, or its submitter-resident; else 404."""
    with db.connect() as conn:
        row = _the_request(conn, request_id)
        require_request_viewer(conn, user, row)
    return {"request": row, "user": user}


def _timestamp() -> str:
    return clock.now().strftime("%Y-%m-%dT%H:%M:%SZ")  # S-2 D6 (S-6 D24)


def _conflict(detail: str) -> JSONResponse:
    return JSONResponse(status_code=409, content={"detail": detail})


def json_body(model, access_dependency):
    """Step 4 and 5: validate the body only after the access dependency has passed (ADR 0004).
    Content-Type is not read (S-1 D15). FastAPI caches the access dependency per request, so it
    runs once even when the route also asks for it."""

    async def dependency(request: Request, _access=Depends(access_dependency)):
        try:
            return model.model_validate_json(await request.body())
        except ValidationError as exc:
            raise Invalid(models.to_invalid(exc)) from None

    return dependency


def _request_body(model) -> dict:
    """OpenAPI requestBody for a body read by `json_body` (backend-design section 7)."""
    return {"requestBody": {"required": True, "content": {"application/json": {
        "schema": {"$ref": f"#/components/schemas/{model.__name__}"}}}}}


def create_app() -> FastAPI:
    db.init_db()
    app = FastAPI(title="CommunityConnect", redirect_slashes=False)

    @app.exception_handler(NotFound)
    async def _not_found(request: Request, exc: NotFound):
        return JSONResponse(status_code=404, content={"detail": "Not found"})

    @app.exception_handler(StarletteHTTPException)
    async def _http_error(request: Request, exc: StarletteHTTPException):
        # D21: unknown paths use the same 404 body as hidden records; other framework
        # errors (405, the 401 from app.auth) keep their {"detail": ...} message.
        detail = "Not found" if exc.status_code == 404 else exc.detail
        return JSONResponse(status_code=exc.status_code, content={"detail": detail},
                            headers=getattr(exc, "headers", None))

    @app.exception_handler(Invalid)
    async def _invalid(request: Request, exc: Invalid):
        return JSONResponse(status_code=422, content={"detail": exc.message})

    @app.exception_handler(RequestValidationError)
    async def _framework_invalid(request: Request, exc: RequestValidationError):
        # Section 3: framework validation errors use the same shape and message.
        return JSONResponse(status_code=422, content={"detail": "Invalid request body"})

    @app.exception_handler(Exception)
    async def _server_error(request: Request, exc: Exception):
        # Section 3; S-6 D36 step 6: never a traceback in the body.
        return JSONResponse(status_code=500, content={"detail": "Internal server error"})

    @app.get("/admin/estate-summary", response_model=models.EstateSummaryOut)
    def get_estate_summary(user: int = Depends(current_user)):
        # Scope and all aggregates share one read-only MVCC snapshot (S-19 D3).
        as_of = clock.now().astimezone(timezone.utc).replace(microsecond=0)
        with db.connect() as conn:
            conn.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY")
            community_ids = require_admin_anywhere(conn, user)
            resident_counts, resident_total = estate_resident_counts(conn, community_ids)
            return db.estate_summary(conn, community_ids, resident_counts, resident_total, as_of)

    @app.post("/communities/{community_id}/requests", status_code=201,
              response_model=models.RequestOut, openapi_extra=_request_body(models.RequestIn))
    def submit_request(
        membership: dict = Depends(community_resident),  # R3
        body: models.RequestIn = Depends(json_body(models.RequestIn, community_resident)),
    ):
        with db.connect() as conn:
            return conn.execute(
                "INSERT INTO requests (community_id, unit_id, submitted_by, category, description,"
                " status, created_at) VALUES (%s, %s, %s, %s, %s, 'Open', %s) RETURNING *",
                (membership["community_id"], membership["unit_id"], membership["user_id"],
                 body.category, body.description, _now()),
            ).fetchone()

    @app.get("/communities/{community_id}/requests", response_model=list[models.RequestOut])
    def list_requests(membership: dict = Depends(community_resident)):  # D10, D19
        with db.connect() as conn:
            return conn.execute(
                "SELECT * FROM requests WHERE community_id = %s AND submitted_by = %s"
                " ORDER BY created_at DESC, id DESC",  # D2, D11
                (membership["community_id"], membership["user_id"]),
            ).fetchall()

    @app.get("/requests/{request_id}", response_model=models.RequestOut)
    def get_request(request_id: str, user: int = Depends(current_user)):
        rid = _parse_id(request_id)
        with db.connect() as conn:
            row = conn.execute("SELECT * FROM requests WHERE id = %s", (rid,)).fetchone()
            if row is None:
                raise NotFound()
            require_resident(conn, user, row["community_id"])
            if row["submitted_by"] != user:  # R1: hidden answers like missing (R2)
                raise NotFound()
            return row

    @app.post("/communities/{community_id}/payment-schedules", status_code=201,
              response_model=models.ScheduleOut, openapi_extra=_request_body(models.ScheduleIn))
    def create_payment_schedule(
        membership: dict = Depends(community_resident),  # S-6 D7, D22
        body: models.ScheduleIn = Depends(json_body(models.ScheduleIn, community_resident)),
    ):
        with db.connect() as conn:
            # D22: duplicate check follows validation, even if the unit already has a schedule.
            existing = conn.execute(
                "SELECT id FROM schedules WHERE unit_id = %s", (membership["unit_id"],)
            ).fetchone()
            if existing is not None:
                return JSONResponse(status_code=409,
                                    content={"detail": "Schedule already exists"})
            return conn.execute(
                "INSERT INTO schedules (unit_id, method, day_of_month, token, active, created_at)"
                " VALUES (%s, %s, %s, %s, TRUE, %s) RETURNING *",
                (membership["unit_id"], body.method, body.day_of_month, body.token,
                 clock.now().strftime("%Y-%m-%dT%H:%M:%SZ")),
            ).fetchone()

    @app.get("/communities/{community_id}/payment-schedules/mine",
             response_model=models.ScheduleOut)
    def get_my_payment_schedule(membership: dict = Depends(community_resident)):
        with db.connect() as conn:
            row = conn.execute(
                "SELECT * FROM schedules WHERE unit_id = %s", (membership["unit_id"],)
            ).fetchone()
            if row is None:
                raise NotFound()
            return row

    @app.get("/communities/{community_id}/payments", response_model=list[models.PaymentOut])
    def list_payments(community_id: str, month: str | None = None,
                      user: int = Depends(current_user)):
        cid = _parse_id(community_id)
        with db.connect() as conn:
            unit_id = require_payment_viewer(conn, user, cid)  # S-6 D8/D23 decided in access.py
            if month is None or re.fullmatch(r"[0-9]{4}-(0[1-9]|1[0-2])", month) is None:
                raise Invalid("Invalid month")
            query = (
                "SELECT p.id, p.unit_id, p.billing_month, p.amount_cents, p.method, "
                "p.status, p.attempt, p.created_at FROM payments p "
                "JOIN units u ON u.id = p.unit_id "
                "WHERE u.community_id = %s AND p.billing_month = %s"
            )
            params: tuple = (cid, month)
            if unit_id is not None:  # a resident: only their own unit (D8)
                query += " AND p.unit_id = %s"
                params += (unit_id,)
            query += " ORDER BY p.unit_id, p.attempt, p.id"
            return conn.execute(query, params).fetchall()

    @app.post("/communities/{community_id}/units/{unit_id}/manual-payments", status_code=201,
              response_model=models.PaymentOut,
              openapi_extra=_request_body(models.ManualPaymentIn))
    def record_manual_payment(
        target: dict = Depends(community_manager_unit),  # S-6 D37 steps 1-4, INV-17
        body: models.ManualPaymentIn = Depends(
            json_body(models.ManualPaymentIn, community_manager_unit)),  # step 5
    ):
        # Step 6 (D27, OQ5, CD-3): each refusal is a 409 with its own message.
        try:
            return payments.record_manual_payment(target["unit_id"], body.billing_month)
        except payments.AlreadyPaid:
            detail = "Payment already recorded"
        except payments.PaymentPending:
            detail = "Scheduled payment is pending"
        except payments.DuesNotConfigured:
            detail = "Dues are not set"
        return JSONResponse(status_code=409, content={"detail": detail})

    # ------------------------------------------------------------------ S-2 status workflow

    @app.get("/communities/{community_id}/manager/requests",
             response_model=list[models.ManagerRequestOut])
    def list_manager_requests(community_id: int = Depends(community_manager)):  # D5, INV-22
        with db.connect() as conn:
            return db.manager_requests(conn, community_id)

    @app.post("/requests/{request_id}/status", response_model=models.ManagerRequestOut,
              openapi_extra=_request_body(models.StatusIn))
    def change_status(
        target: dict = Depends(request_manager),  # steps 1-3, INV-18
        body: models.StatusIn = Depends(json_body(models.StatusIn, request_manager)),  # 4-5
    ):
        rid = target["request"]["id"]
        with db.connect_read_committed() as conn:
            current = db.lock_request(conn, rid)["status"]  # D4: serialized under the row lock
            new = body.status
            if new == current:
                return _conflict("Status is unchanged")
            if current == "Open" and new == "Resolved":
                return _conflict("Status must move to In progress first")  # AC-8
            if _STATUS_RANK[new] < _STATUS_RANK[current]:
                return _conflict("Status cannot move back")  # D3, OQ1 (no backward moves)
            change = db.change_request_status(conn, rid, current, new, target["user"],
                                              _timestamp())
            events.request_status_changed(conn, {**change, "community_id":
                                                 target["request"]["community_id"],
                                                 "unit_id": target["request"]["unit_id"]})
            return db.manager_request(conn, rid)

    @app.post("/requests/{request_id}/reopen", response_model=models.RequestOut)
    def reopen_request(target: dict = Depends(request_submitter)):  # INV-21; body ignored
        rid = target["request"]["id"]
        with db.connect_read_committed() as conn:
            row = db.lock_request(conn, rid)
            if row["status"] != "Resolved":
                return _conflict("Only a resolved request can be reopened")
            resolved_at = db.last_resolved_at(conn, rid)  # D11: no history, no reopen
            window = timedelta(days=settings.REOPEN_WINDOW_DAYS)
            if resolved_at is None or clock.now() - datetime.strptime(
                    resolved_at, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc) >= window:
                return _conflict("Reopen window has passed")
            change = db.change_request_status(conn, rid, "Resolved", "Open", target["user"],
                                              _timestamp())
            events.request_status_changed(conn, {**change, "community_id": row["community_id"],
                                                 "unit_id": row["unit_id"]})
            return conn.execute("SELECT * FROM requests WHERE id = %s", (rid,)).fetchone()

    @app.post("/requests/{request_id}/follow-ups", status_code=201,
              response_model=models.RequestOut, openapi_extra=_request_body(models.RequestIn))
    def follow_up_request(
        target: dict = Depends(request_submitter),  # D10, INV-21
        body: models.RequestIn = Depends(json_body(models.RequestIn, request_submitter)),
    ):
        old = target["request"]
        with db.connect_read_committed() as conn:
            if db.lock_request(conn, old["id"])["status"] != "Resolved":
                return _conflict("Only a resolved request can have a follow-up")
            return conn.execute(  # INV-23: same community and unit; the link never changes
                "INSERT INTO requests (community_id, unit_id, submitted_by, category, description,"
                " status, created_at, related_request_id)"
                " VALUES (%s, %s, %s, %s, %s, 'Open', %s, %s) RETURNING *",
                (old["community_id"], old["unit_id"], target["user"], body.category,
                 body.description, _now(), old["id"]),
            ).fetchone()

    @app.get("/requests/{request_id}/status-changes",
             response_model=list[models.StatusChangeOut])
    def list_status_changes(target: dict = Depends(request_viewer)):  # D7
        with db.connect() as conn:
            return db.status_changes(conn, target["request"]["id"])

    if settings.DEMO_MODE:  # S-6 D36: the route exists only in demo mode; otherwise 404 (D21)

        @app.post("/payment-runs", response_model=models.RunResultOut,
                  openapi_extra=_request_body(models.PaymentRunIn))
        def start_payment_run(
            _user: int = Depends(any_manager),
            body: models.PaymentRunIn = Depends(json_body(models.PaymentRunIn, any_manager)),
        ):
            # A plain def: the run blocks, so it runs in the threadpool, not on the event loop.
            today = (date.fromisoformat(body.today) if body.today is not None
                     else clock.now().date())  # D36 step 3: the UTC date of clock.now()
            with db.payment_run_lock() as taken:  # D32, INV-15
                if not taken:
                    return JSONResponse(status_code=409,
                                        content={"detail": "Payment run already in progress"})
                result = payments.run_due_payments(today)  # D31: a stop becomes 500 (step 6)
            return {"charged": result.charged, "failed": result.failed,
                    "skipped": result.skipped}

    # ADR 0005, S-1 D21 (FA-1): the built page under /app/ only. No catch-all route: every path
    # outside /app/ keeps the 404 {"detail": "Not found"} rule, and a missing file under /app/
    # gets the same 404 through the HTTP-error handler above.
    if (WEB_DIST / "index.html").is_file():
        app.mount("/app", StaticFiles(directory=WEB_DIST, html=True), name="page")

    def _openapi() -> dict:
        """Publish every model under components.schemas (backend-design section 7)."""
        if app.openapi_schema is None:
            schema = get_openapi(title=app.title, version=app.version, routes=app.routes)
            published = schema.setdefault("components", {}).setdefault("schemas", {})
            for model in _PUBLISHED_MODELS:
                published.setdefault(model.__name__, model.model_json_schema(
                    ref_template="#/components/schemas/{model}"))
            # Section 3: every error is {"detail": "<message>"}, so FastAPI's default
            # validation-error schema (detail as a list) is replaced by ErrorOut.
            published.pop("HTTPValidationError", None)
            published.pop("ValidationError", None)
            error_body = {"application/json": {
                "schema": {"$ref": "#/components/schemas/ErrorOut"}}}
            for path, operations in schema.get("paths", {}).items():
                for method, operation in operations.items():
                    responses = operation.setdefault("responses", {})
                    responses.pop("422", None)
                    for status in _ERROR_STATUSES.get((method, path), ()):
                        responses[status] = {"description": _ERROR_DESCRIPTIONS[status],
                                             "content": error_body}
            # S-6 D9: `month` is required (missing or malformed is 422 "Invalid month").
            payments = schema.get("paths", {}).get(
                "/communities/{community_id}/payments", {}).get("get")
            for parameter in (payments or {}).get("parameters", []):
                if parameter.get("name") == "month":
                    parameter["required"] = True
                    parameter["schema"] = {"type": "string",
                                           "pattern": "^[0-9]{4}-(0[1-9]|1[0-2])$",
                                           "title": "Month"}
            app.openapi_schema = schema
        return app.openapi_schema

    app.openapi = _openapi
    return app



_app = None


def __getattr__(name: str):
    """`app.main:app` for uvicorn (D16), built on first use so that importing this module
    does not need a running database. The processor is set here, once, from the settings
    (S-6 D28, D38); create_app() never changes it."""
    global _app
    if name == "app":
        if _app is None:
            processor.configure_from_settings()  # an unknown PROCESSOR stops the start
            _app = create_app()
        return _app
    raise AttributeError(name)
