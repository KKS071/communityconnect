--liquibase formatted sql
--changeset communityconnect:001-baseline
CREATE TABLE IF NOT EXISTS communities (
    id   BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name TEXT NOT NULL UNIQUE CHECK (char_length(name) BETWEEN 1 AND 100)
);
CREATE TABLE IF NOT EXISTS units (
    id           BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    community_id BIGINT NOT NULL REFERENCES communities(id),
    label        TEXT NOT NULL CHECK (char_length(label) BETWEEN 1 AND 20),
    UNIQUE (community_id, label)
);
CREATE TABLE IF NOT EXISTS users (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY
);
CREATE TABLE IF NOT EXISTS memberships (
    user_id      BIGINT NOT NULL REFERENCES users(id),
    community_id BIGINT NOT NULL REFERENCES communities(id),
    role         TEXT NOT NULL CHECK (role IN ('resident', 'board_member', 'manager', 'admin')),
    unit_id      BIGINT REFERENCES units(id),
    PRIMARY KEY (user_id, community_id)
);
CREATE TABLE IF NOT EXISTS requests (
    id           BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    community_id BIGINT NOT NULL REFERENCES communities(id),
    unit_id      BIGINT NOT NULL REFERENCES units(id),
    submitted_by BIGINT NOT NULL REFERENCES users(id),
    category     TEXT NOT NULL,
    description  TEXT NOT NULL CHECK (char_length(description) >= 1),
    status       TEXT NOT NULL CHECK (status IN ('Open', 'In progress', 'Resolved')),
    created_at   TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS schedules (
    id           BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    unit_id      BIGINT NOT NULL UNIQUE REFERENCES units(id),
    method       TEXT NOT NULL CHECK (method IN ('ach', 'debit', 'credit')),
    day_of_month INTEGER NOT NULL CHECK (day_of_month BETWEEN 1 AND 28),
    token        TEXT NOT NULL CHECK (char_length(btrim(token)) > 0),
    active       BOOLEAN NOT NULL DEFAULT TRUE,
    created_at   TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS payments (
    id              BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    unit_id         BIGINT NOT NULL REFERENCES units(id),
    billing_month   TEXT NOT NULL CHECK (billing_month ~ '^[0-9]{4}-(0[1-9]|1[0-2])$'),
    amount_cents    BIGINT NOT NULL CHECK (amount_cents > 0),
    method          TEXT NOT NULL CHECK (method IN ('ach', 'debit', 'credit', 'manual')),
    status          TEXT NOT NULL CHECK (status IN ('Pending', 'Paid', 'Failed')),
    attempt         INTEGER NOT NULL CHECK (attempt >= 1),
    idempotency_key TEXT NOT NULL UNIQUE,
    processor_id    TEXT,
    created_at      TEXT NOT NULL
);
CREATE UNIQUE INDEX IF NOT EXISTS payments_one_paid_per_unit_month
    ON payments (unit_id, billing_month) WHERE status = 'Paid';
CREATE TABLE IF NOT EXISTS request_status_changes (
    id          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    request_id  BIGINT NOT NULL REFERENCES requests(id),
    from_status TEXT NOT NULL CHECK (from_status IN ('Open', 'In progress', 'Resolved')),
    to_status   TEXT NOT NULL CHECK (to_status IN ('Open', 'In progress', 'Resolved')),
    changed_by  BIGINT REFERENCES users(id),
    changed_at  TEXT NOT NULL,
    CHECK (to_status <> from_status)
);
CREATE INDEX IF NOT EXISTS request_status_changes_by_request
    ON request_status_changes (request_id, id);
ALTER TABLE communities ADD COLUMN IF NOT EXISTS dues_amount_cents BIGINT CHECK (dues_amount_cents > 0);
ALTER TABLE payments ADD COLUMN IF NOT EXISTS failed_on TEXT CHECK (failed_on ~ '^[0-9]{4}-[0-9]{2}-[0-9]{2}$');
ALTER TABLE requests ADD COLUMN IF NOT EXISTS related_request_id BIGINT REFERENCES requests(id);

--rollback DROP TABLE IF EXISTS request_status_changes;
--rollback DROP TABLE IF EXISTS payments;
--rollback DROP TABLE IF EXISTS schedules;
--rollback DROP TABLE IF EXISTS requests;
--rollback DROP TABLE IF EXISTS memberships;
--rollback DROP TABLE IF EXISTS users;
--rollback DROP TABLE IF EXISTS units;
--rollback DROP TABLE IF EXISTS communities;
