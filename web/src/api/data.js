// The page's only data module (AGENTS.md). Every network call the page makes goes through here.
//
// v0 (Phase 6 step 2): no network yet. Data lives in the browser's localStorage, so the page can
// be built and pinned by characterization tests (handout 5a) before this module is switched to
// the API (5b). Function names and signatures stay the same after the switch.
//
// Every function is async and resolves to {ok: true, status, data} or {ok: false, status, detail}.

import { CATEGORIES, METHODS, MEMBERSHIPS, UNITS } from '../demo.js'

const KEY = 'communityconnect.v0'
const MAX_DESCRIPTION_CHARS = 2000
const DUES = { 1: 18500 } // cents; Mountain Ridge only, as the demo loader sets
const DECLINED_TOKENS = ['pm_card_chargeDeclined']

let currentUser = null

export function setCurrentUser(id) {
  currentUser = id == null || id === '' ? null : Number(id)
}

export function getCurrentUser() {
  return currentUser
}

/** Forget everything stored (tests and the "reset" button). */
export function resetStore() {
  globalThis.localStorage?.removeItem(KEY)
}

function load() {
  const raw = globalThis.localStorage?.getItem(KEY)
  return raw ? JSON.parse(raw) : { nextId: 1, requests: [], schedules: [], payments: [] }
}

function save(db) {
  globalThis.localStorage?.setItem(KEY, JSON.stringify(db))
}

const ok = (status, data) => ({ ok: true, status, data })
const fail = (status, detail) => ({ ok: false, status, detail })
const NOT_FOUND = () => fail(404, 'Not found')

function now() {
  return new Date().toISOString().replace(/\.\d{3}Z$/, 'Z')
}

function caller() {
  return MEMBERSHIPS.some((m) => m.user === currentUser) ? currentUser : null
}

function membership(userId, communityId, role) {
  return MEMBERSHIPS.find(
    (m) => m.user === userId && m.community === Number(communityId) && m.role === role,
  )
}

const MONTH = /^[0-9]{4}-(0[1-9]|1[0-2])$/

export async function submitRequest(communityId, { category, description } = {}) {
  const user = caller()
  if (user === null) return fail(401, 'Unknown user')
  const m = membership(user, communityId, 'resident')
  if (!m) return NOT_FOUND()
  if (typeof category !== 'string' || typeof description !== 'string') {
    return fail(422, 'Invalid request body')
  }
  const text = description.trim()
  if (text.length === 0) return fail(422, 'Description is required')
  if (text.length > MAX_DESCRIPTION_CHARS) return fail(422, 'Description is too long')
  if (!CATEGORIES.includes(category)) return fail(422, 'Unknown category')
  const db = load()
  const request = {
    id: db.nextId++,
    community_id: m.community,
    unit_id: m.unit,
    category,
    description: text,
    status: 'Open',
    created_at: now(),
    submitted_by: user,
  }
  db.requests.push(request)
  save(db)
  return ok(201, publicRequest(request))
}

function publicRequest({ submitted_by: _ignored, ...rest }) {
  return rest
}

export async function listRequests(communityId) {
  const user = caller()
  if (user === null) return fail(401, 'Unknown user')
  if (!membership(user, communityId, 'resident')) return NOT_FOUND()
  const mine = load()
    .requests.filter((r) => r.community_id === Number(communityId) && r.submitted_by === user)
    .sort((a, b) => b.id - a.id)
  return ok(200, mine.map(publicRequest))
}

export async function getRequest(requestId) {
  const user = caller()
  if (user === null) return fail(401, 'Unknown user')
  const request = load().requests.find((r) => r.id === Number(requestId))
  if (!request || request.submitted_by !== user) return NOT_FOUND()
  return ok(200, publicRequest(request))
}

export async function createSchedule(communityId, { method, day_of_month, token } = {}) {
  const user = caller()
  if (user === null) return fail(401, 'Unknown user')
  const m = membership(user, communityId, 'resident')
  if (!m) return NOT_FOUND()
  if (typeof method !== 'string' || !Number.isInteger(day_of_month) || typeof token !== 'string') {
    return fail(422, 'Invalid request body')
  }
  if (!METHODS.includes(method)) return fail(422, 'Unknown method')
  if (day_of_month < 1 || day_of_month > 28) return fail(422, 'Day must be 1 to 28')
  if (!token.trim()) return fail(422, 'Token is required')
  const db = load()
  if (db.schedules.some((s) => s.unit_id === m.unit)) return fail(409, 'Schedule already exists')
  const schedule = { id: db.nextId++, unit_id: m.unit, method, day_of_month, token, active: true }
  db.schedules.push(schedule)
  save(db)
  return ok(201, publicSchedule(schedule))
}

function publicSchedule({ token: _secret, ...rest }) {
  return rest
}

export async function getMySchedule(communityId) {
  const user = caller()
  if (user === null) return fail(401, 'Unknown user')
  const m = membership(user, communityId, 'resident')
  if (!m) return NOT_FOUND()
  const schedule = load().schedules.find((s) => s.unit_id === m.unit)
  return schedule ? ok(200, publicSchedule(schedule)) : NOT_FOUND()
}

export async function listPayments(communityId, month) {
  const user = caller()
  if (user === null) return fail(401, 'Unknown user')
  const resident = membership(user, communityId, 'resident')
  const manager = membership(user, communityId, 'manager')
  if (!resident && !manager) return NOT_FOUND()
  if (typeof month !== 'string' || !MONTH.test(month)) return fail(422, 'Invalid month')
  const units = UNITS.filter((u) => u.community === Number(communityId)).map((u) => u.id)
  const rows = load()
    .payments.filter((p) => units.includes(p.unit_id) && p.billing_month === month)
    .filter((p) => !resident || p.unit_id === resident.unit)
    .sort((a, b) => a.unit_id - b.unit_id || a.attempt - b.attempt || a.id - b.id)
  return ok(200, rows)
}

export async function runPayments(today) {
  const user = caller()
  if (user === null) return fail(401, 'Unknown user')
  if (!MEMBERSHIPS.some((m) => m.user === user && m.role === 'manager')) return NOT_FOUND()
  if (today !== undefined && (typeof today !== 'string' || !/^\d{4}-\d{2}-\d{2}$/.test(today))) {
    return fail(422, 'Invalid date')
  }
  const date = today ?? new Date().toISOString().slice(0, 10)
  const month = date.slice(0, 7)
  const day = Number(date.slice(8, 10))
  const db = load()
  const counts = { charged: 0, failed: 0, skipped: 0 }
  for (const s of db.schedules) {
    const unit = UNITS.find((u) => u.id === s.unit_id)
    if (s.method === 'ach' || !DUES[unit.community] || day < s.day_of_month) continue
    const existing = db.payments.filter((p) => p.unit_id === s.unit_id && p.billing_month === month)
    if (existing.some((p) => p.status === 'Paid')) {
      counts.skipped += 1
      continue
    }
    if (existing.length > 0) continue // v0: no retry yet
    const declined = DECLINED_TOKENS.includes(s.token)
    db.payments.push({
      id: db.nextId++,
      unit_id: s.unit_id,
      billing_month: month,
      amount_cents: DUES[unit.community],
      method: s.method,
      status: declined ? 'Failed' : 'Paid',
      attempt: 1,
      created_at: now(),
    })
    counts[declined ? 'failed' : 'charged'] += 1
  }
  save(db)
  return ok(200, counts)
}

export async function recordManualPayment(communityId, unitId, billingMonth) {
  const user = caller()
  if (user === null) return fail(401, 'Unknown user')
  if (!membership(user, communityId, 'manager')) return NOT_FOUND()
  const unit = UNITS.find((u) => u.id === Number(unitId) && u.community === Number(communityId))
  if (!unit) return NOT_FOUND()
  if (typeof billingMonth !== 'string') return fail(422, 'Invalid request body')
  if (!MONTH.test(billingMonth)) return fail(422, 'Invalid billing month')
  const db = load()
  const existing = db.payments.filter((p) => p.unit_id === unit.id && p.billing_month === billingMonth)
  if (existing.some((p) => p.status === 'Paid')) return fail(409, 'Payment already recorded')
  if (!DUES[unit.community]) return fail(409, 'Dues are not set')
  const payment = {
    id: db.nextId++,
    unit_id: unit.id,
    billing_month: billingMonth,
    amount_cents: DUES[unit.community],
    method: 'manual',
    status: 'Paid',
    attempt: 1,
    created_at: now(),
  }
  db.payments.push(payment)
  save(db)
  return ok(201, payment)
}
