# Amendment to docs/requirements/backlog.md for S-2 and S-3 (DRAFT)

**Status:** DRAFT prepared by Claude Code for team review (production v1, 2026-12-08). Humans change the backlog (AGENTS.md). AC-7 to AC-12 stay exactly as written. The criteria below add what the 2026-12-08 production-readiness review asks for; AC-30 to AC-38 are taken by the review's new stories, so these start at AC-39. Each is **Proposed (agent)**; the owner is the evidence owner in `evidence-log.md`. No new interview evidence is claimed: where a criterion rests on the review or on a team proposal rather than an interview, it says so.

Sample data as in the backlog: Mountain Ridge, Pine Hollow and Elm Court; M1 manages Mountain Ridge and Pine Hollow; M2 manages only Elm Court; R1 lives in unit 12 and R3 in unit 20 of Mountain Ridge.

## S-2: Manager updates a request's status (add after AC-10)

**Evidence (unchanged):** E-1, E-2, E-12. Review additions: manager request list, timestamped changes and the S-12 event (review, "Original stories still to build"); reopen window and linked follow-up (review DD-5, Proposed, owner Kundan Singh; rests on Q-6, which is Team-sourced).

- **AC-39** Given Mountain Ridge has an Open request from December 1, an Open request from December 3 and an In progress request from November 20, and Pine Hollow has an Open request from November 1, When M1 opens Mountain Ridge's request list, Then the list shows the December 1 request first, then the December 3 request, then the In progress request, and does not show the Pine Hollow request. *(Evidence: E-1, E-12; owner Kundan Singh.)*
- **AC-40** Given R1's request is Open, When M1 sets it to In progress, Then the request's status history shows one change from Open to In progress, made by a manager, with the time of the change. *(Evidence: E-2; owner Kundan Singh. This change is also the event S-12 delivers; AC-30 and AC-31 test delivery.)*
- **AC-41** Given R1's request was Resolved REOPEN_WINDOW_DAYS or more ago, When R1 reopens it, Then the portal shows "Reopen window has passed" and the request stays Resolved. *(Evidence: none from interviews; review DD-5 and Q-6; owner Kundan Singh.)*
- **AC-42** Given R1's request was Resolved REOPEN_WINDOW_DAYS or more ago, When R1 reports the same problem again as a follow-up to it, Then R1's request list shows a new Open request, and M1's Mountain Ridge request list shows that new request linked to the old one. *(Evidence: none from interviews; review DD-5, feeds S-13; owner Kundan Singh.)*
- **AC-43** Given R1's request is Open, When R1 tries to set its status to Resolved, Then the portal shows "Not found" and the request stays Open. *(Evidence: none from interviews; the S-1 access rule, S-1 R2 and D3; owner Kundan Singh.)*

## S-3: Manager switches between communities (add after AC-12)

**Evidence (unchanged):** E-3. Review addition: the community name on every panel and every row the manager sees (review; M1 saw two identical panels). Partly shipped in commit `6967577` (area titles).

- **AC-44** Given M1 manages Mountain Ridge and Pine Hollow and each has one Open request, When M1 selects Pine Hollow, Then the request panel's title and every request row show "Pine Hollow", and no row shows "Mountain Ridge". *(Evidence: E-3; owner Sandeep Garg.)*
- **AC-45** Given M1 has Mountain Ridge's request list open, When M1 selects Pine Hollow before Mountain Ridge's list has finished loading, Then only Pine Hollow's requests are shown once loading ends. *(Evidence: E-3; owner Sandeep Garg. A page criterion: the API cannot see the page's selection, S-3 D1.)*

## Traceability rows to add (docs/requirements/traceability.md)

| Evidence ID | Story ID | AC ID | Test name | Implementation commit |
|---|---|---|---|---|
| E-1, E-12 | S-2 | AC-39 | Not yet written | — |
| E-2 | S-2 | AC-40 | Not yet written | — |
| Q-6 (DD-5) | S-2 | AC-41 | Not yet written | — |
| Q-6 (DD-5) | S-2 | AC-42 | Not yet written | — |
| — (S-1 R2) | S-2 | AC-43 | Not yet written | — |
| E-3 | S-3 | AC-44 | Not yet written | — |
| E-3 | S-3 | AC-45 | Not yet written | — |

## INVEST note

S-2's "E: the reopen window is unknown until Q-6 is answered" becomes "E: estimable once DD-5 is accepted"; Q-6 stays Open in the evidence log until then. S-3 now depends on S-2 as well as S-1, because AC-11 and AC-44 use S-2's manager list.
