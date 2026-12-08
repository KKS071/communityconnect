"""Domain events (docs/design/S-2.md D8). Called inside the transaction that made the change, so
an event and its effects commit together. No network call is ever made here."""


def request_status_changed(conn, change: dict) -> None:
    """A request's status changed (S-2 D8). `change` is the new request_status_changes row plus
    the request's community_id and unit_id. Does nothing until S-12 (notifications) is built;
    S-12 inserts its notification rows here, in the same transaction."""
    return None
