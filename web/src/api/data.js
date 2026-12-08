// The page's only data module (AGENTS.md). Every network call the page makes goes through here.
//
// v1 (handout 5b): calls the API (docs/backend-design.md §4) with the caller in the X-User-Id
// header (S-1 D1). Names and signatures are the same as v0's (localStorage, commit e61e3f8).
// Every function is async and resolves to {ok: true, status, data} or {ok: false, status, detail}.
//
// Base URL: '' (same origin) when the page is served by FastAPI at /app/ or through the Vite dev
// proxy; VITE_API_BASE (for example http://127.0.0.1:8000) when tests call a running API.

const BASE = (import.meta.env && import.meta.env.VITE_API_BASE) || ''

let currentUser = null

export function setCurrentUser(id) {
  currentUser = id == null || id === '' ? null : Number(id)
}

export function getCurrentUser() {
  return currentUser
}

/** v0 kept data in the browser; the API keeps it on the server, so there is nothing to reset. */
export function resetStore() {}

async function call(method, path, body) {
  const headers = {}
  if (currentUser !== null) headers['X-User-Id'] = String(currentUser)
  const init = { method, headers }
  if (body !== undefined) {
    headers['Content-Type'] = 'application/json'
    init.body = JSON.stringify(body)
  }
  let response
  try {
    response = await fetch(`${BASE}${path}`, init)
  } catch {
    return { ok: false, status: 0, detail: 'The server could not be reached' }
  }
  let payload = null
  try {
    payload = await response.json()
  } catch {
    payload = null
  }
  if (response.ok) return { ok: true, status: response.status, data: payload }
  const detail = payload && typeof payload.detail === 'string' ? payload.detail : response.statusText
  return { ok: false, status: response.status, detail }
}

const id = (value) => encodeURIComponent(String(value))

export function submitRequest(communityId, { category, description } = {}) {
  return call('POST', `/communities/${id(communityId)}/requests`, { category, description })
}

export function listRequests(communityId) {
  return call('GET', `/communities/${id(communityId)}/requests`)
}

export function getRequest(requestId) {
  return call('GET', `/requests/${id(requestId)}`)
}

export function createSchedule(communityId, { method, day_of_month, token } = {}) {
  return call('POST', `/communities/${id(communityId)}/payment-schedules`, {
    method,
    day_of_month,
    token,
  })
}

export function getMySchedule(communityId) {
  return call('GET', `/communities/${id(communityId)}/payment-schedules/mine`)
}

export function listPayments(communityId, month) {
  return call(
    'GET',
    `/communities/${id(communityId)}/payments?month=${encodeURIComponent(String(month))}`,
  )
}

/** Demo mode only (S-6 D36): without `today` the server uses its own UTC date. */
export function runPayments(today) {
  return call('POST', '/payment-runs', today === undefined ? {} : { today })
}

export function recordManualPayment(communityId, unitId, billingMonth) {
  return call(
    'POST',
    `/communities/${id(communityId)}/units/${id(unitId)}/manual-payments`,
    { billing_month: billingMonth },
  )
}

// ---------------------------------------------------------------- S-2 (docs/design/S-2.md §4)

/** A manager's list of a community's requests, oldest Open first (S-2 D5). */
export function listManagerRequests(communityId) {
  return call('GET', `/communities/${id(communityId)}/manager/requests`)
}

/** A manager moves a request to "In progress" or "Resolved" (S-2 D1-D3). */
export function changeStatus(requestId, status) {
  return call('POST', `/requests/${id(requestId)}/status`, { status })
}

/** The submitter reopens a Resolved request within REOPEN_WINDOW_DAYS (S-2 R4, AC-9). */
export function reopenRequest(requestId) {
  return call('POST', `/requests/${id(requestId)}/reopen`)
}

/** The submitter reports the same problem again, linked to the old request (S-2 D10, AC-42). */
export function followUpRequest(requestId, { category, description } = {}) {
  return call('POST', `/requests/${id(requestId)}/follow-ups`, { category, description })
}

/** A request's status history, oldest first (S-2 D7). */
export function listStatusChanges(requestId) {
  return call('GET', `/requests/${id(requestId)}/status-changes`)
}


/** S-19: the server scopes this live summary to the caller's admin communities. */
export function getEstateSummary() {
  return call('GET', '/admin/estate-summary')
}
