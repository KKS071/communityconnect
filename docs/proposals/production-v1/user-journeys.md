# CommunityConnect: personas and user journeys

**Status:** PROPOSED for the team (production v1, 2026-12-08). Written by Claude Code at Gustavo
Abreu's request, to make the review's user journeys human and concrete.

**About the personas:** they are **fictional composites**. Their names, ages and details are
invented. Every pain point they feel comes from the team's own evidence: the four interviews,
INT-01 to INT-04 (`docs/interviews/interviews.md`), and the evidence log, E-1 to E-21 and A-1 to
A-5 (`docs/requirements/evidence-log.md`), cited by ID. No resident or tenant was interviewed
(review, "Research to validate the decisions"), so the resident and tenant personas are the
least certain. The planned resident and tenant interviews should test them first.

Each persona maps to a demo user (`scripts/load_demo_data.py`), so every journey can be walked in
the running app once its stories are built.

**Story status key:**
- ✅ built;
- 🟦 design accepted;
- 🟨 proposed (`docs/proposals/production-v1/`);
- ⬜ planned (backlog).

---

## The people

| Persona | Role (demo user) | Based on | What they want | What hurts today |
|---|---|---|---|---|
| **Maria Alvarez** | Owner living in unit 12, Mountain Ridge (R1) | Residents as described in INT-01, INT-02, INT-04 | Report a problem once and stop chasing it; pay dues without thinking about it | Hears nothing after reporting (E-1, E-2); walks to the office to ask (E-12); once paid the same month twice (E-9) |
| **Jordan Reyes** | Tenant renting unit 7, Mountain Ridge (planned T1) | Tenants as described in INT-02 | Get the leak in the home they live in fixed | Tenants report most problems, but the manager can't discuss the owner's account with them (E-11) |
| **Dana Whitfield** | Portfolio manager of Mountain Ridge and Pine Hollow (M1) | INT-01, a portfolio manager with 7 HOAs | Fewer "any update?" emails; one safe place for every community | A third of her email is update requests (E-1); once answered with another community's information (E-3); sent one notice 7 times and still missed a community (E-4) |
| **Sam Okoro** | On-site manager of Elm Court (M2) | INT-02, an on-site manager of one 420-unit association | Stop the walk-ins and repeated emails | Residents come to the office to ask about status (E-12); emailed the pet policy 5 times in one month (E-19); a shutoff notice went unseen (E-13) |
| **Priya Natarajan** | Volunteer board treasurer, Mountain Ridge (B1) | INT-03, a volunteer treasurer of a 160-home community | Walk into every board meeting with current numbers | Got the delinquency report 2 hours before the meeting (E-14); an owner nearly went to collections over an unposted payment (E-15); a draft budget leaked (E-5, E-20) |
| **Lee Chen** | Accounting coordinator for a management company (no app role yet) | INT-04, a coordinator for 12 communities | Payments that match accounts without hand work | ACH returns arrive 3 to 5 days later (E-10); a missed home sale left the new owner without statements for 2 months (E-18); a reminder went to someone who had just paid (E-16) |

---

## Journey 1: Maria reports a leak, and stops chasing it

> *"I just want to know someone's on it."* (a fictional line; it reflects E-1, E-2 and E-12)

| # | Moment | What Maria does and feels | CommunityConnect | Story | Status |
|---|---|---|---|---|---|
| 1 | Notices water under the kitchen sink on a Tuesday evening | Annoyed, a little worried about damage | Opens CommunityConnect on her phone; the form fits the screen | S-1 | ✅ |
| 2 | Reports it | Wants it done in one go | Picks "Plumbing", writes "Kitchen sink leaks", adds a photo of the puddle | S-1, S-11 | ✅ / ⬜ |
| 3 | Sees it filed | Relief: it's on record | The list shows **Open** with today's date | S-1 AC-1 | ✅ |
| 4 | Dana starts the job next morning | Maria isn't checking, and doesn't need to | Status becomes **In progress**; Maria gets one email and one portal notice | S-2 AC-7, S-12 AC-30/31 | 🟦 / 🟨 |
| 5 | The plumber fixes it | Wants closure without asking | Status becomes **Resolved**; Maria is told | S-2, S-12 | 🟦 / 🟨 |
| 6 | Two days later it drips again | Frustrated, but it's easy to say so | Taps **Reopen** (within 7 days); it is Open again and Dana sees it at the top of her list | S-2 AC-9, AC-39 | 🟦 |

**What changes for Maria:** she reports once and is told about every change, and she never walks
to the office. **Measures:** "any update?" emails fall from about a third of a manager's email
to under 10%. Median time to first status change is under 1 business day (review).

---

## Journey 2: Jordan, a tenant, gets the ceiling leak fixed

> *"It's my bedroom ceiling, not the owner's."*

| # | Moment | What Jordan does and feels | CommunityConnect | Story | Status |
|---|---|---|---|---|---|
| 1 | Water stain spreading on the bedroom ceiling | Worried; unsure who to call | Signs in with the invite the manager sent (magic link) | NFR-1, S-9 | 🟨 |
| 2 | Reports it | Expects to be taken seriously as the person living there | Files a request for unit 7 | S-9 AC-27 | 🟨 |
| 3 | The request moves forward | Wants updates, not the owner's business | Jordan **and** the owner, who lives elsewhere, are each told about every change | S-12 AC-30 | 🟨 |
| 4 | Jordan looks around the app | Doesn't see the owner's account, and doesn't expect to | No payments page for a tenant | S-9, NFR-2 | 🟨 |
| 5 | The lease ends in June | (Not on Jordan's mind) | Access to unit 7 ends at the end of the lease date | S-9, DD-4 | 🟨 |

**What changes:** the person who lives with the problem can report it and follow it, while the
owner's finances stay private (E-11).

---

## Journey 3: Maria smells gas at night

> *"Is this a request, or is this 911?"*

| # | Moment | What Maria does and feels | CommunityConnect | Story | Status |
|---|---|---|---|---|---|
| 1 | Smells gas in the kitchen at 11 pm | Scared; reaches for her phone | Opens the request form | S-16 | 🟨 |
| 2 | Chooses "Gas smell" | Needs to be told what to do | The form stops and shows **"Call 911 now"** with a tap-to-call link and the after-hours number. It files nothing | S-16 AC-36 | 🟨 |
| 3 | If it turns out not to be an emergency | Calmer | She confirms "It is not an emergency" and files a normal request | S-16 | 🟨 |

**What changes:** the app never makes someone in danger fill in a form first. This is the human
decision of 2026-12-08; the list of emergencies (DD-7) still needs the team's confirmation.

---

## Journey 4: Maria pays dues without remembering a date

> *"I forgot, again."* (the treasurer's words about most late payers, E-21)

| # | Moment | What Maria does and feels | CommunityConnect | Story | Status |
|---|---|---|---|---|---|
| 1 | Sets up autopay once | Wants to never think about it again | Chooses day 5, debit card or bank account, through the processor's form; no card number reaches the app | S-6 AC-18, NFR-3 | ✅ / 🟨 |
| 2 | Sees what she'll pay | Wants no surprises | Dues, any card fee, and the total, shown before she confirms. No fee on debit or bank | S-18 AC-38, DD-9 | 🟨 (fee off until the legal check) |
| 3 | The 5th arrives | Doesn't notice, and that's the point | Charged once, even if the run restarts | S-6 AC-19, AC-20 | ✅ |
| 4 | Pays the plumber's bill by check out of habit, and almost pays dues twice | Worried she paid twice (E-9) | The month already shows **Paid**; a second payment for it is refused | S-6, INV-9 | ✅ |
| 5 | Wants to check | Wants a straight answer | Payments shows the amount due, next charge date, last payment and receipts | S-17 AC-37 | 🟨 |
| 6 | Her card is declined | Embarrassed | Retried after the delay; a reminder only if still unpaid after the grace period | S-6 AC-22, S-7 | ✅ / ⬜ |

**What changes:** no double payments (E-9), no reminders after paying (E-16), and a balance she
can see without calling (INT-04:P08).

---

## Journey 5: Dana runs two communities without mixing them up

> *"Wrong tab, wrong community: that's the mistake I'm afraid of."* (reflects E-3)

| # | Moment | What Dana does and feels | CommunityConnect | Story | Status |
|---|---|---|---|---|---|
| 1 | Starts the day | Wants to see what's waiting | Each area is titled with its community, e.g. "Mountain Ridge · Manager" | S-3 (partial) | ✅ |
| 2 | Opens Mountain Ridge's requests | Wants the oldest problems first | Oldest **Open** request at the top, every row naming its community | S-2 AC-39, S-3 AC-44 | 🟦 / 🟨 |
| 3 | Starts Maria's leak | Wants the resident told without writing an email | Sets **In progress**; Maria is told automatically; the change is timestamped | S-2 AC-7, AC-40, S-12 | 🟦 / 🟨 |
| 4 | Tries to close a request she never started | Moving fast | "Status must move to In progress first" | S-2 AC-8 | 🟦 |
| 5 | Switches to Pine Hollow | Anxious about mixing data | Only Pine Hollow's requests show; late Mountain Ridge results are discarded | S-3 AC-11, AC-45 | 🟨 |
| 6 | A pool closure affects three communities | Doesn't want to send it 7 times (E-4) | One announcement to the communities she chooses; owners and tenants receive it | S-5 | ⬜ |
| 7 | Records a check that arrived | Afraid of posting it to the wrong unit (E-8) | Picks the unit from her community's list; the entry is logged with her name and the time | S-6 AC-21, NFR-5 | ✅ / 🟨 |

**What changes:** zero answers given with another community's information (E-3), and no
mass-email loops.

---

## Journey 6: Sam stops the walk-ins at Elm Court

> *"Anything that stops people walking into my office would be great."* (INT-02:P12)

| # | Moment | What Sam does and feels | CommunityConnect | Story | Status |
|---|---|---|---|---|---|
| 1 | A resident knocks to ask about a work order | Interrupted, again (E-12) | Points them to the app, where the status and date are already visible | S-1, S-2 | ✅ / 🟦 |
| 2 | Another pet-policy email arrives (E-19) | Tired of repeating it | Pet policy posted once in Documents; residents and tenants read it there | S-10 | ⬜ |
| 3 | A water shutoff is coming (E-13) | Worried people will miss it | Announcement by email and portal notice, with failed sends shown to Sam | S-5, NFR-6 | ⬜ / 🟨 |

---

## Journey 7: Priya walks into the board meeting prepared

> *"If I could see who's paid without asking, that'd be worth it on its own."* (INT-03:P11)

| # | Moment | What Priya does and feels | CommunityConnect | Story | Status |
|---|---|---|---|---|---|
| 1 | The week before the meeting | Dreading the 2-hour scramble (E-14) | Opens the board view any time: collected, pending and overdue dues | S-8, S-13 AC-33 | ⬜ / 🟨 |
| 2 | An owner looks late | Careful: last time it was a posting delay (E-15) | **Pending** is shown apart from **Overdue**, so an unposted payment is never called late | S-8 | ⬜ |
| 3 | Asks "where does our money and time go?" | Wants patterns, not anecdotes | Request counts and median days to resolve by category and month; repeat problems flagged; units only, no names | S-13 AC-32 | 🟨 |
| 4 | Shares the draft budget with the board | Burned before by a leak (E-5, E-20) | Board-only folder; no link that works for anyone; access ends when a member leaves the board (E-6) | S-4 | ⬜ |

---

## Journey 8: Lee keeps the books straight

> *"The bank tells us three to five days later."* (reflects E-10)

| # | Moment | What Lee does and feels | CommunityConnect | Story | Status |
|---|---|---|---|---|---|
| 1 | A bank payment comes back returned | Frustrated: it was already counted as paid (E-10) | Marked **Returned**; the month is unpaid again; the community's returned-payment fee is added; the owner and manager are told | S-14 AC-34 | 🟨 |
| 2 | Reminders go out | Afraid of reminding someone who paid that morning (E-16) | Reminders go only to owners with no Paid or Pending payment, checked right before sending | S-7 | ⬜ |
| 3 | Unit 12 is sold | Doesn't want a repeat of the missed sale (E-18) | The manager records the closing date; the new owner sees the account from then on; the old owner no longer does | S-15 AC-35 | ⬜ |
| 4 | Month-end review | Needs a trail | Exports the audit log of manual payments and changes (who and when) | NFR-5 | 🟨 |

---

## What the journeys tell us to build first

1. **Maria and Dana's request loop** (Journeys 1, 5, 6): S-2, accepted and next to build, then
   S-12 notifications and S-3 community switching. This loop answers the top pain point:
   E-1, E-2, E-12.
2. **Safety** (Journey 3): S-16 is small and page-only.
3. **Jordan** (Journey 2): S-9 and NFR-2. They need the owner/tenant model decision (README,
   blocking decision 2).
4. **Money** (Journeys 4, 8): NFR-3 Stripe test mode, S-14, S-17, S-18. They need the DD-9 legal
   check and the ACH decision.
5. **Priya** (Journey 7): S-8, S-13 and S-4, after the data they summarise exists.

## Open questions the personas raise

- **Maria:** would she really use the app instead of walking in (A-1)? Would she save a card or
  bank account (A-3)? Test both in resident interviews.
- **Jordan:** no tenant has been interviewed. Tenant interviews come first.
- **Dana:** is one login for many communities what managers want (A-2)?
- **Priya:** which maintenance views would a board really use (S-13)? Ask 2 or 3 boards.
