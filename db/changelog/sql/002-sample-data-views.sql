--liquibase formatted sql
--changeset communityconnect:002-sample-data-views
CREATE OR REPLACE VIEW v_people_and_roles AS
SELECT person.id AS user_id,
       membership.community_id,
       community.name AS community_name,
       membership.role,
       membership.unit_id,
       unit.label AS unit_label
FROM users person
LEFT JOIN memberships membership ON membership.user_id = person.id
LEFT JOIN communities community ON community.id = membership.community_id
LEFT JOIN units unit ON unit.id = membership.unit_id;

CREATE OR REPLACE VIEW v_requests_by_community AS
SELECT request.id AS request_id,
       request.community_id,
       community.name AS community_name,
       request.unit_id,
       unit.label AS unit_label,
       request.category,
       request.status,
       request.created_at,
       COALESCE(history.changed_at, request.created_at) AS last_changed_at
FROM requests request
JOIN communities community ON community.id = request.community_id
JOIN units unit ON unit.id = request.unit_id
LEFT JOIN LATERAL (
    SELECT change.changed_at
    FROM request_status_changes change
    WHERE change.request_id = request.id
    ORDER BY change.id DESC
    LIMIT 1
) history ON TRUE;

CREATE OR REPLACE VIEW v_payments_by_month AS
SELECT payment.id AS payment_id,
       unit.community_id,
       community.name AS community_name,
       payment.unit_id,
       unit.label AS unit_label,
       payment.billing_month,
       payment.method,
       payment.status,
       payment.amount_cents,
       payment.attempt
FROM payments payment
JOIN units unit ON unit.id = payment.unit_id
JOIN communities community ON community.id = unit.community_id;

--rollback DROP VIEW IF EXISTS v_payments_by_month;
--rollback DROP VIEW IF EXISTS v_requests_by_community;
--rollback DROP VIEW IF EXISTS v_people_and_roles;
