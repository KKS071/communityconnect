// A small in-memory fake of the eight API routes the page uses (docs/backend-design.md §4), for
// the page's component tests (handout 5b). Install it with vi.stubGlobal('fetch', api.fetch).
//
// Statuses, messages and response bodies follow the contract: §3 error shape {"detail": ...},
// §4 routes and response models (ScheduleOut has no token, INV-8), §5 check order (S-1 D6 for
// requests), and S-6 D21, D25, D34, D36, D37. The people, communities and units are the demo
// memberships in ../demo.js; Mountain Ridge's dues are 18500 cents (scripts/load_demo_data.py),
// and no other community has dues set (S-6 D14, D30).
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
import { CATEGORIES, MEMBERSHIPS, UNITS } from '../demo.js'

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
  const state = { requests: [], schedules: [], payments: [], nextId: 1, calls: [] }
  const nowIso = () => new Date().toISOString().replace(/\.\d{3}Z$/, 'Z')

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

  function postRequest(user, cid, text) {
    const m = membership(user, cid, 'resident')
    const b = body(text)
    if (typeof b.category !== 'string' || typeof b.description !== 'string') {
      fail(422, 'Invalid request body')
    }
    const description = b.description.trim()
    if (description === '') fail(422, 'Description is required') // S-1 D6: description first
    if (!CATEGORIES.includes(b.category)) fail(422, 'Unknown category')
    const r = {
      id: state.nextId++,
      community_id: cid,
      unit_id: m.unit,
      submitted_by: user,
      category: b.category,
      description,
      status: 'Open',
      created_at: nowIso(),
    }
    state.requests.push(r)
    return json(201, requestOut(r))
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

  const routes = [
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
