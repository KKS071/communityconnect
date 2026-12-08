"""Typed request and response models (docs/backend-design.md section 7; S-1 D7 and S-6 D12, FA-3).

Request models check the body's shape and types strictly, then its values in field order. A
failed validation is turned into one 422 message by `to_invalid`:
- any shape or type problem (not a JSON object, malformed JSON, a missing field, a wrong type)
  is "Invalid request body", whatever else is wrong (backend-design section 5 step 4);
- otherwise the first value-rule message, in field order (section 5 step 5).

Value rules raise `PydanticCustomError(VALUE_ERROR, <message>)` with the exact section 4 message.
Settings are read when a body is checked, never copied at import (S-1 D8). Extra fields are
ignored. This module must not import `app.main`; task 3 wraps the message in `main.Invalid`.

Response models list exactly the section 4 fields, so a stored token, idempotency key,
processor_id or failed_on can never be returned (INV-8).
"""

import re
from datetime import date

from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator
from pydantic_core import PydanticCustomError

from app import settings

INVALID_BODY = "Invalid request body"
VALUE_ERROR = "cc_value"  # error type of a value rule; any other error type is a shape error

_METHODS = ("ach", "debit", "credit")  # S-6 D21; section 5 schema CHECK
_BILLING_MONTH = re.compile(r"[0-9]{4}-(0[1-9]|1[0-2])")  # S-6 D9 format, INV-14
_DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")  # S-6 D36 step 3: exactly YYYY-MM-DD
_STATUSES = ("Open", "In progress", "Resolved")  # S-1 section 5; S-2 D2


def _value_error(message: str) -> PydanticCustomError:
    return PydanticCustomError(VALUE_ERROR, message)


def to_invalid(exc: ValidationError) -> str:
    """The 422 message for a failed request body (backend-design section 5 steps 4 and 5)."""
    errors = exc.errors()
    if not errors or any(e["type"] != VALUE_ERROR for e in errors):
        return INVALID_BODY
    return errors[0]["msg"]  # errors follow field order


class _RequestBody(BaseModel):
    model_config = ConfigDict(strict=True, extra="ignore")


# ------------------------------------------------------------------------------ request bodies


class RequestIn(_RequestBody):
    """POST /communities/{community_id}/requests (S-1 section 4; INV-4). Field order is the
    check order of S-1 D6: description, then category."""

    description: str
    category: str

    @field_validator("description")
    @classmethod
    def _description(cls, value: str) -> str:
        value = value.strip()  # S-1 D9
        if len(value) == 0:
            raise _value_error("Description is required")
        if len(value) > settings.MAX_DESCRIPTION_CHARS:
            raise _value_error("Description is too long")
        return value

    @field_validator("category")
    @classmethod
    def _category(cls, value: str) -> str:
        if value not in settings.REQUEST_CATEGORIES:  # S-1 D4: exact, case-sensitive
            raise _value_error("Unknown category")
        return value


class ScheduleIn(_RequestBody):
    """POST /communities/{community_id}/payment-schedules (S-6 D12, D21; INV-7). Values are
    checked in the order method, day_of_month, token. The token is not trimmed."""

    method: str
    day_of_month: int
    token: str

    @field_validator("method")
    @classmethod
    def _method(cls, value: str) -> str:
        if value not in _METHODS:
            raise _value_error("Unknown method")
        return value

    @field_validator("day_of_month")
    @classmethod
    def _day(cls, value: int) -> int:
        if not 1 <= value <= 28:  # S-6 D1
            raise _value_error("Day must be 1 to 28")
        return value

    @field_validator("token")
    @classmethod
    def _token(cls, value: str) -> str:
        if not value.strip():
            raise _value_error("Token is required")
        return value


class ManualPaymentIn(_RequestBody):
    """POST /communities/{community_id}/units/{unit_id}/manual-payments (S-6 D37 step 5;
    INV-14)."""

    billing_month: str

    @field_validator("billing_month")
    @classmethod
    def _billing_month(cls, value: str) -> str:
        if _BILLING_MONTH.fullmatch(value) is None:
            raise _value_error("Invalid billing month")
        return value


class PaymentRunIn(_RequestBody):
    """POST /payment-runs (S-6 D36 step 3). `today` is optional; if present it must be a string
    (null is present and not a string) and a valid YYYY-MM-DD date."""

    today: str | None = None

    @field_validator("today", mode="before")
    @classmethod
    def _today_present_is_a_string(cls, value):
        if value is None:  # an explicit null; an absent field is never validated
            raise ValueError("today must be a string")  # a shape error: "Invalid request body"
        return value

    @field_validator("today")
    @classmethod
    def _today_is_a_date(cls, value: str) -> str:
        if _DATE.fullmatch(value) is None:
            raise _value_error("Invalid date")
        try:
            date.fromisoformat(value)
        except ValueError:
            raise _value_error("Invalid date") from None
        return value


class StatusIn(_RequestBody):
    """POST /requests/{request_id}/status (S-2 §4, D2): the target status, exactly one of Open,
    In progress or Resolved (case-sensitive), otherwise "Unknown status"."""

    status: str

    @field_validator("status")
    @classmethod
    def _status(cls, value: str) -> str:
        if value not in _STATUSES:
            raise _value_error("Unknown status")
        return value


# ----------------------------------------------------------------------------- response models


class _ResponseBody(BaseModel):
    model_config = ConfigDict(extra="ignore")


class RequestOut(_ResponseBody):
    """backend-design section 4."""

    id: int
    community_id: int
    unit_id: int
    category: str
    description: str
    status: str
    created_at: str


class ScheduleOut(_ResponseBody):
    """backend-design section 4. No `token` field, so the token is never returned (INV-8)."""

    id: int
    unit_id: int
    method: str
    day_of_month: int
    active: bool


class PaymentOut(_ResponseBody):
    """backend-design section 4."""

    id: int
    unit_id: int
    billing_month: str
    amount_cents: int
    method: str
    status: str
    attempt: int
    created_at: str


class ErrorOut(_ResponseBody):
    """Every error body (backend-design section 3): {"detail": "<message>"}. Published in the
    OpenAPI document in place of FastAPI's default validation-error schema (contract check 5c)."""

    detail: str


class ManagerRequestOut(_ResponseBody):
    """A request as a manager sees it (S-2 §4): with its community's name, its unit's label, the
    time of its latest status change and the request it follows up, if any."""

    id: int
    community_id: int
    community_name: str
    unit_id: int
    unit_label: str
    category: str
    description: str
    status: str
    created_at: str
    status_changed_at: str
    related_request_id: int | None


class StatusChangeOut(_ResponseBody):
    """One entry of a request's status history (S-2 §4, D7). Never the user id."""

    id: int
    from_status: str
    to_status: str
    changed_by_role: str | None
    changed_at: str


class RunResultOut(_ResponseBody):
    """backend-design section 4; S-6 D16, D36 step 5."""

    charged: int
    failed: int
    skipped: int


# ---------------------------------------------------------------- S-19 aggregate-only responses

class RequestCountsOut(_ResponseBody):
    open: int = Field(ge=0)
    in_progress: int = Field(ge=0)
    resolved: int = Field(ge=0)


class RequestAgeBucketOut(_ResponseBody):
    min_days: int = Field(ge=0)
    max_days_exclusive: int | None
    count: int = Field(ge=0)


class MonthlyPaidOut(_ResponseBody):
    billing_month: str
    amount_cents: int = Field(ge=0)


class EstateTotalsOut(_ResponseBody):
    community_count: int = Field(ge=0)
    unit_count: int = Field(ge=0)
    resident_count: int = Field(ge=0)
    requests_by_status: RequestCountsOut
    requests_by_age: list[RequestAgeBucketOut]
    paid_cents: int = Field(ge=0)


class EstateCommunityOut(_ResponseBody):
    community_id: int
    community_name: str
    unit_count: int = Field(ge=0)
    resident_count: int = Field(ge=0)
    requests_by_status: RequestCountsOut
    requests_by_age: list[RequestAgeBucketOut]
    paid_cents: int = Field(ge=0)
    paid_by_month: list[MonthlyPaidOut]


class EstateSummaryOut(_ResponseBody):
    as_of: str
    totals: EstateTotalsOut
    communities: list[EstateCommunityOut]
    paid_by_month: list[MonthlyPaidOut]
