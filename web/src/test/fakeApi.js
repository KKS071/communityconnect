// A small in-memory fake of the thirteen API routes the page uses (docs/backend-design.md §4: the
// eight S-1 and S-6 routes and the five S-2 routes), for the page's component tests (handout 5b).
// Install it with vi.stubGlobal('fetch', api.fetch).
//
// Statuses, messages and response bodies follow the contract: §3 error shape {"detail": ...},
// §4 routes and response models (ScheduleOut has no token, INV-8; ManagerRequestOut and
// StatusChangeOut, S-2 §4), §5 check order (S-1 D6 for requests; the S-2 rows), S-6 D21, D25,
// D34, D36, D37, and S-2 R1 to R4, D2, D3, D5, D7, D9, D10, D11. The people, communities and
// units are the demo memberships in ../demo.js; Mountain Ridge's dues are 18500 cents
// (scripts/load_demo_data.py), and no other community has dues set (S-6 D14, D30).
//
// Simplifications (only what the page flows need; the real rules are in S-6 and backend-design):
// - The fake processor approves every charge, so a due schedule's attempt 1 becomes Paid at once.
//   There is no Pending state, no decline, no retry (D17, D35), no replay (D26) and no run lock
//   (D32, "Payment run already in progress" is never returned).
// - A run (D25) handles active debit and credit schedules for today's billing month only; ach
//   schedules are ignored and not counted (D34). A due schedule whose month is Paid is skipped;
//   one with no payment gets attempt 1; one with any other payment is left alone and not counted.
// - DEMO_MODE is treated as on. Without `today` the run uses the browser's UTC date.
// - "Description is too long" is not modelled (MAX_DESCRIPTION_CHARS lives in app/settings.py).
// - Manual payments (D37, D27): an existing Paid month gives "Payment already recorded" before the
//   dues are checked; "Scheduled payment is pending" cannot happen because nothing is Pending.
// - created_at is the current UTC time; ids start at 1 per fake.
// - S-2: the clock is the browser's UTC time unless a test sets `api.state.now` to an ISO time
//   (it stands in for app/clock.py::now(), S-2 D6). REOPEN_WINDOW_DAYS below stands in for the
//   setting in app/settings.py (S-2 D9); tests import it rather than repeat the number.
// - S-2: there is no row lock (D4), no concurrency and no events hook (D8); one fake caller acts at
//   a time. Board members and admins have no S-2 access, as in the contract. Follow-ups share the
//   S-1 request-body rules above (so "Description is too long" is not modelled there either).
// - S-2: a status-change row records the caller's role; a reopened request's created_at is kept.
import { CATEGORIES, COMMUNITIES, MEMBERSHIPS, UNITS } from '../demo.js'

/** Stands in for settings.REOPEN_WINDOW_DAYS (S-2 D9). */
export const REOPEN_WINDOW_DAYS = 7
const DAY_MS = 24 * 60 * 60 * 1000
const STATUSES = ['Open', 'In progress', 'Resolved'] // also the manager list's order (S-2 D5)
const FORWARD = { Open: 'In progress', 'In progress': 'Resolved' } // S-2 R2, a manager's moves

const DUES_CENTS = { 1: 18500 }
const ID = /^[1-9][0-9]*$/
const MONTH = /^[0-9]{4}-(0[1-9]|1[0-2])$/

function json(status, body) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  })
}

const error = (status, detail) => json(status, { detail })

class Stop extends Error {
  constructor(response) {
    super('stop')
    this.response = response
  }
}

function fail(status, detail) {
  throw new Stop(error(status, detail))
}

function isObject(value) {
  return value !== null && typeof value === 'object' && !Array.isArray(value)
}

function validDate(text) {
  if (typeof text !== 'string' || !/^\d{4}-\d{2}-\d{2}$/.test(text)) return false
  const d = new Date(`${text}T00:00:00Z`)
  return !Number.isNaN(d.getTime()) && d.toISOString().slice(0, 10) === text
}

export function createFakeApi() {
  const state = {
    requests: [],
    schedules: [],
    payments: [],
    changes: [],
    nextId: 1,
    nextChangeId: 1,
    now: null, // an ISO time a test sets to move the clock (S-2 D6); null is the real time
    calls: [],
  }
  const nowIso = () =>
    (state.now === null ? new Date() : new Date(state.now)).toISOString().replace(/\.\d{3}Z$/, 'Z')

  function caller(headers) {
    const raw = headers.get('X-User-Id')
    if (raw === null || !ID.test(raw)) fail(401, 'Unknown user')
    const user = Number(raw)
    if (!MEMBERSHIPS.some((m) => m.user === user)) fail(401, 'Unknown user')
    return user
  }

  function pathId(text) {
    if (!ID.test(text)) fail(404, 'Not found')
    return Number(text)
  }

  function membership(user, community, role) {
    const m = MEMBERSHIPS.find((x) => x.user === user && x.community === community)
    if (!m || (role && m.role !== role)) fail(404, 'Not found')
    return m
  }

  function body(text) {
    let value
    try {
      value = JSON.parse(text ?? '')
    } catch {
      fail(422, 'Invalid request body')
    }
    if (!isObject(value)) fail(422, 'Invalid request body')
    return value
  }

  const requestOut = (r) => ({
    id: r.id,
    community_id: r.community_id,
    unit_id: r.unit_id,
    category: r.category,
    description: r.description,
    status: r.status,
    created_at: r.created_at,
  })

  // INV-8: no token.
  const scheduleOut = (s) => ({
    id: s.id,
    unit_id: s.unit_id,
    method: s.method,
    day_of_month: s.day_of_month,
    active: s.active,
  })

  const paymentOut = (p) => ({
    id: p.id,
    unit_id: p.unit_id,
    billing_month: p.billing_month,
    amount_cents: p.amount_cents,
    method: p.method,
    status: p.status,
    attempt: p.attempt,
    created_at: p.created_at,
  })

  function addPayment(unitId, month, method) {
    const community = UNITS.find((u) => u.id === unitId).community
    const p = {
      id: state.nextId++,
      unit_id: unitId,
      billing_month: month,
      amount_cents: DUES_CENTS[community],
      method,
      status: 'Paid',
      attempt: 1,
      created_at: nowIso(),
    }
    state.payments.push(p)
    return p
  }

  const isPaid = (unitId, month) =>
    state.payments.some((p) => p.unit_id === unitId && p.billing_month === month && p.status === 'Paid')

  // --- routes --------------------------------------------------------------------------------

  // RequestIn (S-1 D6, D7): shared by a new request and a follow-up (S-2 D10).
  function requestIn(text) {
    const b = body(text)
    if (typeof b.category !== 'string' || typeof b.description !== 'string') {
      fail(422, 'Invalid request body')
    }
    const description = b.description.trim()
    if (description === '') fail(422, 'Description is required') // S-1 D6: description first
    if (!CATEGORIES.includes(b.category)) fail(422, 'Unknown category')
    return { category: b.category, description }
  }

  function addRequest(user, cid, unitId, fields, related) {
    const r = {
      id: state.nextId++,
      community_id: cid,
      unit_id: unitId,
      submitted_by: user,
      category: fields.category,
      description: fields.description,
      status: 'Open',
      created_at: nowIso(),
      related_request_id: related, // S-2 D10: set only at creation
    }
    state.requests.push(r)
    return r
  }

  function postRequest(user, cid, text) {
    const m = membership(user, cid, 'resident')
    const fields = requestIn(text)
    return json(201, requestOut(addRequest(user, cid, m.unit, fields, null)))
  }

  function listRequests(user, cid) {
    membership(user, cid, 'resident')
    const mine = state.requests
      .filter((r) => r.community_id === cid && r.submitted_by === user)
      .sort((a, b) => b.id - a.id) // newest first
    return json(200, mine.map(requestOut))
  }

  function getRequest(user, rid) {
    const r = state.requests.find((x) => x.id === rid)
    const resident = r && MEMBERSHIPS.some(
      (m) => m.user === user && m.community === r.community_id && m.role === 'resident',
    )
    if (!r || !resident || r.submitted_by !== user) fail(404, 'Not found')
    return json(200, requestOut(r))
  }

  function postSchedule(user, cid, text) {
    const m = membership(user, cid, 'resident')
    const b = body(text)
    if (
      typeof b.method !== 'string' ||
      typeof b.day_of_month !== 'number' ||
      !Number.isInteger(b.day_of_month) ||
      typeof b.token !== 'string'
    ) {
      fail(422, 'Invalid request body')
    }
    if (!['ach', 'debit', 'credit'].includes(b.method)) fail(422, 'Unknown method')
    if (b.day_of_month < 1 || b.day_of_month > 28) fail(422, 'Day must be 1 to 28')
    if (b.token.trim() === '') fail(422, 'Token is required')
    if (state.schedules.some((s) => s.unit_id === m.unit)) fail(409, 'Schedule already exists')
    const s = {
      id: state.nextId++,
      unit_id: m.unit,
      method: b.method,
      day_of_month: b.day_of_month,
      token: b.token,
      active: true,
      created_at: nowIso(),
    }
    state.schedules.push(s)
    return json(201, scheduleOut(s))
  }

  function mySchedule(user, cid) {
    const m = membership(user, cid, 'resident')
    const s = state.schedules.find((x) => x.unit_id === m.unit)
    if (!s) fail(404, 'Not found')
    return json(200, scheduleOut(s))
  }

  function listPayments(user, cid, month) {
    const m = membership(user, cid)
    if (m.role !== 'resident' && m.role !== 'manager') fail(404, 'Not found') // OQ4
    if (month === null || !MONTH.test(month)) fail(422, 'Invalid month')
    const units =
      m.role === 'resident' ? [m.unit] : UNITS.filter((u) => u.community === cid).map((u) => u.id)
    const rows = state.payments
      .filter((p) => units.includes(p.unit_id) && p.billing_month === month)
      .sort((a, b) => a.unit_id - b.unit_id || a.attempt - b.attempt || a.id - b.id)
    return json(200, rows.map(paymentOut))
  }

  function run(user, text) {
    if (!MEMBERSHIPS.some((m) => m.user === user && m.role === 'manager')) fail(404, 'Not found')
    const b = body(text)
    if ('today' in b && typeof b.today !== 'string') fail(422, 'Invalid request body')
    if ('today' in b && !validDate(b.today)) fail(422, 'Invalid date')
    const today = b.today ?? new Date().toISOString().slice(0, 10)
    const month = today.slice(0, 7)
    const day = Number(today.slice(8, 10))
    const result = { charged: 0, failed: 0, skipped: 0 }
    for (const s of state.schedules) {
      if (!s.active || s.method === 'ach') continue // D34
      const dueDate = `${month}-${String(s.day_of_month).padStart(2, '0')}`
      if (day < s.day_of_month || dueDate <= s.created_at.slice(0, 10)) continue // D25
      if (isPaid(s.unit_id, month)) {
        result.skipped += 1
      } else if (!state.payments.some((p) => p.unit_id === s.unit_id && p.billing_month === month)) {
        addPayment(s.unit_id, month, s.method)
        result.charged += 1
      }
    }
    return json(200, result)
  }

  function manualPayment(user, cid, uid, text) {
    membership(user, cid, 'manager')
    if (!UNITS.some((u) => u.id === uid && u.community === cid)) fail(404, 'Not found')
    const b = body(text)
    if (typeof b.billing_month !== 'string') fail(422, 'Invalid request body')
    if (!MONTH.test(b.billing_month)) fail(422, 'Invalid billing month')
    if (isPaid(uid, b.billing_month)) fail(409, 'Payment already recorded')
    if (DUES_CENTS[cid] === undefined) fail(409, 'Dues are not set')
    return json(201, paymentOut(addPayment(uid, b.billing_month, 'manual')))
  }

  // --- S-2 routes (docs/design/S-2.md §4, §6; backend-design §4, §5) ----------------------------

  const hasRole = (user, community, role) =>
    MEMBERSHIPS.some((m) => m.user === user && m.community === community && m.role === role)

  const changesOf = (rid) => state.changes.filter((c) => c.request_id === rid).sort((a, b) => a.id - b.id)

  // ManagerRequestOut (S-2 §4): status_changed_at is the latest change's time, else created_at.
  function managerRequestOut(r) {
    const latest = changesOf(r.id).at(-1)
    return {
      id: r.id,
      community_id: r.community_id,
      community_name: COMMUNITIES.find((c) => c.id === r.community_id).name,
      unit_id: r.unit_id,
      unit_label: UNITS.find((u) => u.id === r.unit_id).label,
      category: r.category,
      description: r.description,
      status: r.status,
      created_at: r.created_at,
      status_changed_at: latest ? latest.changed_at : r.created_at,
      related_request_id: r.related_request_id,
    }
  }

  // StatusChangeOut (S-2 §4, D7): the role, never the user id.
  const statusChangeOut = (c) => ({
    id: c.id,
    from_status: c.from_status,
    to_status: c.to_status,
    changed_by_role: c.changed_by_role,
    changed_at: c.changed_at,
  })

  // S-2 R3: every accepted change records exactly one row, with the status before and after.
  function recordChange(r, to, user, role) {
    state.changes.push({
      id: state.nextChangeId++,
      request_id: r.id,
      from_status: r.status,
      to_status: to,
      changed_by: user,
      changed_by_role: role,
      changed_at: nowIso(),
    })
    r.status = to
  }

  // §5 step 3 through the request: a missing or hidden request is the same 404 (INV-2).
  function findRequest(rid) {
    const r = state.requests.find((x) => x.id === rid)
    if (!r) fail(404, 'Not found')
    return r
  }

  // S-2 R4, D10: the submitter, still a resident of the request's community.
  function submitterRequest(user, rid) {
    const r = findRequest(rid)
    if (r.submitted_by !== user || !hasRole(user, r.community_id, 'resident')) fail(404, 'Not found')
    return r
  }

  function managerRequests(user, cid) {
    membership(user, cid, 'manager') // S-2 R1
    const rows = state.requests
      .filter((r) => r.community_id === cid) // S-2 D5, INV-22
      .sort(
        (a, b) =>
          STATUSES.indexOf(a.status) - STATUSES.indexOf(b.status) ||
          (a.created_at < b.created_at ? -1 : a.created_at > b.created_at ? 1 : 0) ||
          a.id - b.id,
      )
    return json(200, rows.map(managerRequestOut))
  }

  function changeStatus(user, rid, text) {
    const r = findRequest(rid)
    if (!hasRole(user, r.community_id, 'manager')) fail(404, 'Not found') // S-2 R1, AC-10, AC-43
    const b = body(text)
    if (typeof b.status !== 'string') fail(422, 'Invalid request body')
    if (!STATUSES.includes(b.status)) fail(422, 'Unknown status') // case-sensitive (S-2 D2)
    // S-2 D3, in state order.
    if (b.status === r.status) fail(409, 'Status is unchanged')
    if (r.status === 'Open' && b.status === 'Resolved') fail(409, 'Status must move to In progress first')
    if (FORWARD[r.status] !== b.status) fail(409, 'Status cannot move back')
    recordChange(r, b.status, user, 'manager')
    return json(200, managerRequestOut(r))
  }

  function reopen(user, rid) {
    const r = submitterRequest(user, rid) // the body is ignored (S-2 §4)
    if (r.status !== 'Resolved') fail(409, 'Only a resolved request can be reopened')
    // S-2 R4: resolved_at is the latest change to Resolved; none at all is D11's case.
    const resolved = changesOf(r.id).filter((c) => c.to_status === 'Resolved').at(-1)
    if (!resolved || Date.parse(nowIso()) - Date.parse(resolved.changed_at) >= REOPEN_WINDOW_DAYS * DAY_MS) {
      fail(409, 'Reopen window has passed')
    }
    recordChange(r, 'Open', user, 'resident')
    return json(200, requestOut(r))
  }

  function followUp(user, rid, text) {
    const old = submitterRequest(user, rid)
    const fields = requestIn(text) // §5: the body's 422s come before the 409
    if (old.status !== 'Resolved') fail(409, 'Only a resolved request can have a follow-up')
    return json(201, requestOut(addRequest(user, old.community_id, old.unit_id, fields, old.id)))
  }

  function statusChanges(user, rid) {
    const r = findRequest(rid)
    const submitter = r.submitted_by === user && hasRole(user, r.community_id, 'resident')
    if (!submitter && !hasRole(user, r.community_id, 'manager')) fail(404, 'Not found') // S-2 D7
    return json(200, changesOf(r.id).map(statusChangeOut))
  }


  // S-19 D1–D11: computed from current test state; no cache or production code is used.
  // Fixed test bounds stand in for the named server setting; page label tests substitute
  // a response with other bounds. This fake does not model database transactions/locks.
  function estateSummary(user) {
    const scope = MEMBERSHIPS.filter((m) => m.user === user && m.role === 'admin').map((m) => m.community)
    if (!scope.length) fail(404, 'Not found')
    const as_of = nowIso()
    const paid = state.payments.filter((p) => p.status === 'Paid' && UNITS.some((u) => u.id === p.unit_id && scope.includes(u.community)))
    const months = [...new Set(paid.map((p) => p.billing_month))].sort()
    const axis = []
    if (months.length) {
      let [year, month] = months[0].split('-').map(Number)
      const [lastYear, lastMonth] = months.at(-1).split('-').map(Number)
      while (year * 12 + month <= lastYear * 12 + lastMonth) {
        axis.push(`${String(year).padStart(4, '0')}-${String(month).padStart(2, '0')}`)
        if (++month === 13) { year++; month = 1 }
      }
    }
    const monthly = (payments) => axis.map((billing_month) => ({ billing_month,
      amount_cents: payments.filter((p) => p.billing_month === billing_month).reduce((s, p) => s + p.amount_cents, 0) }))
    const counts = (requests) => ({
      open: requests.filter((r) => r.status === 'Open').length,
      in_progress: requests.filter((r) => r.status === 'In progress').length,
      resolved: requests.filter((r) => r.status === 'Resolved').length,
    })
    const ages = (requests) => [[0, 7], [7, 30], [30, null]].map(([min_days, max_days_exclusive]) => ({
      min_days, max_days_exclusive,
      count: requests.filter((r) => {
        if (!['Open', 'In progress'].includes(r.status)) return false
        const age = Math.max(0, Math.floor((Date.parse(as_of) - Date.parse(r.created_at)) / DAY_MS))
        return age >= min_days && (max_days_exclusive === null || age < max_days_exclusive)
      }).length,
    }))
    const residents = (ids) => new Set(MEMBERSHIPS.filter((m) => ids.includes(m.community) && m.role === 'resident').map((m) => m.user)).size
    const communities = COMMUNITIES.filter((c) => scope.includes(c.id)).sort((a, b) => a.id - b.id).map((c) => {
      const units = UNITS.filter((u) => u.community === c.id)
      const requests = state.requests.filter((r) => r.community_id === c.id)
      const payments = paid.filter((p) => units.some((u) => u.id === p.unit_id))
      return { community_id: c.id, community_name: c.name, unit_count: units.length, resident_count: residents([c.id]),
        requests_by_status: counts(requests), requests_by_age: ages(requests),
        paid_cents: payments.reduce((s, p) => s + p.amount_cents, 0), paid_by_month: monthly(payments) }
    })
    const requests = state.requests.filter((r) => scope.includes(r.community_id))
    return json(200, { as_of, totals: { community_count: communities.length,
      unit_count: communities.reduce((s, c) => s + c.unit_count, 0), resident_count: residents(scope),
      requests_by_status: counts(requests), requests_by_age: ages(requests), paid_cents: paid.reduce((s, p) => s + p.amount_cents, 0) },
      communities, paid_by_month: monthly(paid) })
  }

  const routes = [
    [/^\/admin\/estate-summary$/, { GET: (u) => estateSummary(u) }],
    [/^\/communities\/([^/]+)\/requests$/, { POST: (u, [c], q, t) => postRequest(u, pathId(c), t), GET: (u, [c]) => listRequests(u, pathId(c)) }],
    [/^\/requests\/([^/]+)$/, { GET: (u, [r]) => getRequest(u, pathId(r)) }],
    [/^\/communities\/([^/]+)\/payment-schedules$/, { POST: (u, [c], q, t) => postSchedule(u, pathId(c), t) }],
    [/^\/communities\/([^/]+)\/payment-schedules\/mine$/, { GET: (u, [c]) => mySchedule(u, pathId(c)) }],
    [/^\/communities\/([^/]+)\/payments$/, { GET: (u, [c], q) => listPayments(u, pathId(c), q.get('month')) }],
    [/^\/payment-runs$/, { POST: (u, p, q, t) => run(u, t) }],
    [
      /^\/communities\/([^/]+)\/units\/([^/]+)\/manual-payments$/,
      { POST: (u, [c, n], q, t) => manualPayment(u, pathId(c), pathId(n), t) },
    ],
    [/^\/communities\/([^/]+)\/manager\/requests$/, { GET: (u, [c]) => managerRequests(u, pathId(c)) }],
    [/^\/requests\/([^/]+)\/status$/, { POST: (u, [r], q, t) => changeStatus(u, pathId(r), t) }],
    [/^\/requests\/([^/]+)\/reopen$/, { POST: (u, [r]) => reopen(u, pathId(r)) }],
    [/^\/requests\/([^/]+)\/follow-ups$/, { POST: (u, [r], q, t) => followUp(u, pathId(r), t) }],
    [/^\/requests\/([^/]+)\/status-changes$/, { GET: (u, [r]) => statusChanges(u, pathId(r)) }],
  ]

  async function fakeFetch(input, init = {}) {
    const url = new URL(String(input), 'http://fake.test')
    const method = (init.method ?? 'GET').toUpperCase()
    const headers = new Headers(init.headers)
    state.calls.push({ method, path: url.pathname + url.search, headers, body: init.body })
    try {
      const route = routes.find(([pattern]) => pattern.test(url.pathname))
      if (!route) return error(404, 'Not found')
      const handler = route[1][method]
      if (!handler) return error(405, 'Method Not Allowed')
      const user = caller(headers) // §5 step 1: the caller comes first
      const params = url.pathname.match(route[0]).slice(1)
      return handler(user, params, url.searchParams, init.body)
    } catch (e) {
      if (e instanceof Stop) return e.response
      throw e
    }
  }

  return { fetch: fakeFetch, state }
}
