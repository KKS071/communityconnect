# Proposed amendment to docs/requirements/backlog.md for S-9, S-12 and NFR-2

**Status:** DRAFT by Claude Code, 2026-12-08. Evidence IDs are from `docs/requirements/evidence-log.md`.
Where a criterion rests on a review decision rather than an interview, it says so; no interview
evidence is invented. Named settings are in capitals. Sample people: tenant T1 of unit 7 in Mountain
Ridge (lease 2026-09-01 to 2027-08-31), O7 the owner of unit 7 who does not live there, T0 a former
tenant of unit 7 (lease ended 2026-08-31), R1 the owner-occupant of unit 12, R3 of unit 20, R2 of
Pine Hollow, M1 and B1 as before.

## S-9: Tenant submits a request (keep AC-27; add)

**Evidence:** E-11; Q-5 (lease end, review DD-4 Proposed); decision 2026-12-08 (tenants use the app).

- **AC-27** *(unchanged)* Given tenant T1 rents unit 7 in Mountain Ridge, When T1 signs in, Then T1
  sees the Requests page and no Payments page.
- **AC-50** Given tenant T1 rents unit 7 in Mountain Ridge, When T1 submits a request with category
  "Plumbing" and description "Bathroom ceiling leaks", Then T1's request list shows that request for
  unit 7 with status Open and today's date. *(E-11)*
- **AC-51** Given T1 rents unit 7 and unit 7 has a Paid payment for this month, When T1 opens the
  Mountain Ridge payments for this month or unit 7's payment schedule, Then the portal shows
  "Not found" and no payment or schedule details. *(E-11; decision 2026-12-08)*
- **AC-52** Given T0's lease of unit 7 ended yesterday and T0 submitted a request during the lease,
  When T0 opens the Mountain Ridge request list or that request, Then the portal shows "Not found".
  *(Q-5; review DD-4, Proposed)*

INVEST note for S-9: E now passes for the link and the end of access (S-9 D1 to D7, Proposed);
recording tenancies through the portal stays open (S-9 OQ2).

## S-12: Request notifications to tenant and owner (new story)

As a tenant or an owner, I want to be told when a request for my unit changes status, so that I do
not have to ask the manager for updates.

**Evidence:** E-1, E-2, E-11; decision 2026-12-08. Depends on S-2 and S-9.

- **AC-30** *(from the review, verbatim)* Given tenant T1 of unit 7 submitted a request, When M1
  sets it to In progress, Then T1 and the owner of unit 7 each receive one email and one portal
  notice.
- **AC-31** *(from the review, verbatim)* Given the owner lives in unit 12 with no tenant, When the
  status changes, Then only that owner is notified
- **AC-53** Given T1 turned off request update emails, When M1 sets T1's request to In progress, Then
  T1 receives one portal notice and no email, and O7 still receives one email and one portal notice.
  *(No interview evidence; review NFR-6)*
- **AC-54** Given the email service is unavailable the first time T1's notice is sent, When the
  sender runs again after NOTIFY_RETRY_DELAY_SECONDS, Then T1 has received exactly one email for
  that status change. *(E-13; review NFR-6)*
- **AC-55** Given T1's email failed NOTIFY_MAX_ATTEMPTS times, When M1 opens Mountain Ridge's
  notification failures, Then one failed email for unit 7 to a tenant is listed, without T1's name
  or address. *(Review NFR-6 "failed sends visible to the manager"; NFR-8)*
- **AC-56** Given T0's lease of unit 7 ended and T0 had submitted a request during the lease, When M1
  sets that request to In progress, Then O7 is notified and T0 receives nothing. *(E-11; Q-5;
  review DD-4, Proposed)*
- **AC-57** Given T1 submitted a request for unit 7, When M1 sets it to In progress, Then R1, R3,
  R2, B1 and M1 receive no notice about it. *(E-3, E-11)*
- **AC-58** Given T1 submitted "Bathroom ceiling leaks" for unit 7, When O7 receives the notice that
  it is In progress, Then the notice shows unit 7, the category Plumbing and the status In progress,
  and does not show the description or T1's name. *(E-11; review NFR-8)*

Note on AC-31: its trailing period is missing in the review's wording; kept verbatim. "Only that
owner" is tested as: R1 receives one email and one portal notice, and no other user receives any.

## NFR-2: Authorization (one new criterion)

- **AC-59** Given B1's board term in Mountain Ridge ended yesterday, When B1 opens the Board Only
  folder, Then the portal shows "Not found". *(E-6; review DD-3, Proposed.)* Testable through the
  API only once S-4 exists; until then NFR-2's unit test on `access.require_member` covers it.

## Ranking

Per the 2026-12-08 decision, S-9 moves above the cut line (review: P0) and S-12 is P0. Where they sit
relative to S-2 is the team's choice; S-12 cannot start before S-2 and S-9.
