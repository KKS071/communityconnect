// Unit tests of the page's data module after the switch to fetch (handout 5b). A stub fetch stands
// in for the API. Expected values come from docs/backend-design.md §3 (error shape {"detail"}),
// §4 (the eight routes the page uses) and S-1 D1 (the caller in X-User-Id), and from the 5b task:
// every function resolves to {ok: true, status, data} or {ok: false, status, detail}.
import { afterEach, beforeEach, describe, expect, test, vi } from 'vitest'
import * as data from './data.js'

let fetchMock

function jsonResponse(status, body, statusText = '') {
  return new Response(JSON.stringify(body), {
    status,
    statusText,
    headers: { 'Content-Type': 'application/json' },
  })
}

function lastCall() {
  const [url, init] = fetchMock.mock.calls.at(-1)
  return { url, init }
}

beforeEach(() => {
  fetchMock = vi.fn(async () => jsonResponse(200, []))
  vi.stubGlobal('fetch', fetchMock)
  data.setCurrentUser(null)
})

afterEach(() => {
  vi.unstubAllGlobals()
})

describe('X-User-Id (S-1 D1, D14)', () => {
  test('S-1 D1: no X-User-Id header is sent while no user is set', async () => {
    await data.listRequests(1)
    expect(lastCall().init.headers).toEqual({})
  })

  test('S-1 D1: the chosen user is sent in X-User-Id', async () => {
    data.setCurrentUser(6)
    expect(data.getCurrentUser()).toBe(6)
    await data.listRequests(1)
    expect(lastCall().init.headers).toEqual({ 'X-User-Id': '6' })
  })

  test('S-1 D1: a user id given as a string from the selector is sent as that id', async () => {
    data.setCurrentUser('3')
    await data.getMySchedule(1)
    expect(lastCall().init.headers).toEqual({ 'X-User-Id': '3' })
  })

  test("5b: setCurrentUser('') and setCurrentUser(null) clear the user", async () => {
    data.setCurrentUser(1)
    data.setCurrentUser('')
    expect(data.getCurrentUser()).toBe(null)
    await data.listRequests(1)
    expect(lastCall().init.headers).toEqual({})

    data.setCurrentUser(1)
    data.setCurrentUser(null)
    expect(data.getCurrentUser()).toBe(null)
    await data.listRequests(1)
    expect(lastCall().init.headers).toEqual({})
  })
})

describe('routes, methods and bodies (backend-design §4)', () => {
  test('§4: GET calls send no body and no Content-Type', async () => {
    data.setCurrentUser(1)
    await data.listRequests(1)
    const { url, init } = lastCall()
    expect(url).toBe('/communities/1/requests')
    expect(init.method).toBe('GET')
    expect(init.body).toBe(undefined)
    expect(init.headers).toEqual({ 'X-User-Id': '1' })
  })

  test('§4, AC-1: submitRequest POSTs {category, description} as JSON', async () => {
    data.setCurrentUser(1)
    await data.submitRequest(1, { category: 'Plumbing', description: 'Leak' })
    const { url, init } = lastCall()
    expect(url).toBe('/communities/1/requests')
    expect(init.method).toBe('POST')
    expect(init.headers).toEqual({ 'X-User-Id': '1', 'Content-Type': 'application/json' })
    expect(JSON.parse(init.body)).toEqual({ category: 'Plumbing', description: 'Leak' })
  })

  test('§4, AC-4: getRequest GETs /requests/{id}', async () => {
    await data.getRequest(7)
    expect(lastCall().url).toBe('/requests/7')
    expect(lastCall().init.method).toBe('GET')
  })

  test('§4: path ids are URL-encoded', async () => {
    await data.getRequest('a/b c')
    expect(lastCall().url).toBe('/requests/a%2Fb%20c')
  })

  test('§4, AC-18: createSchedule POSTs {method, day_of_month, token}', async () => {
    await data.createSchedule(1, { method: 'debit', day_of_month: 5, token: 'pm_card_visa' })
    const { url, init } = lastCall()
    expect(url).toBe('/communities/1/payment-schedules')
    expect(init.method).toBe('POST')
    expect(init.headers).toEqual({ 'Content-Type': 'application/json' })
    expect(JSON.parse(init.body)).toEqual({ method: 'debit', day_of_month: 5, token: 'pm_card_visa' })
  })

  test('§4, AC-18: getMySchedule GETs .../payment-schedules/mine', async () => {
    await data.getMySchedule(2)
    expect(lastCall().url).toBe('/communities/2/payment-schedules/mine')
    expect(lastCall().init.method).toBe('GET')
  })

  test('§4, AC-19: listPayments sends the month as a query parameter', async () => {
    await data.listPayments(1, '2026-12')
    expect(lastCall().url).toBe('/communities/1/payments?month=2026-12')
    expect(lastCall().init.method).toBe('GET')
  })

  test('§4: the month query value is URL-encoded', async () => {
    await data.listPayments(1, '2026 12&x=1')
    expect(lastCall().url).toBe('/communities/1/payments?month=2026%2012%26x%3D1')
  })

  test('D36: runPayments() without a date POSTs {} to /payment-runs', async () => {
    await data.runPayments()
    const { url, init } = lastCall()
    expect(url).toBe('/payment-runs')
    expect(init.method).toBe('POST')
    expect(init.body).toBe('{}')
    expect(init.headers).toEqual({ 'Content-Type': 'application/json' })
  })

  test('D36: runPayments(today) POSTs {today}', async () => {
    await data.runPayments('2099-01-05')
    expect(JSON.parse(lastCall().init.body)).toEqual({ today: '2099-01-05' })
  })

  test('D37, AC-21: recordManualPayment POSTs {billing_month} to the unit route', async () => {
    data.setCurrentUser(6)
    await data.recordManualPayment(1, 2, '2026-12')
    const { url, init } = lastCall()
    expect(url).toBe('/communities/1/units/2/manual-payments')
    expect(init.method).toBe('POST')
    expect(init.headers).toEqual({ 'X-User-Id': '6', 'Content-Type': 'application/json' })
    expect(JSON.parse(init.body)).toEqual({ billing_month: '2026-12' })
  })

  test('5b: with VITE_API_BASE unset the paths are same-origin (no prefix)', async () => {
    await data.getRequest(1)
    expect(lastCall().url.startsWith('/requests/')).toBe(true)
  })
})

// S-2 routes: docs/design/S-2.md §4 and docs/backend-design.md §4 (the S-2 rows).
describe('S-2 routes, methods and bodies (S-2 §4)', () => {
  test('S-2 §4, AC-39: listManagerRequests GETs /communities/{id}/manager/requests with no body', async () => {
    data.setCurrentUser(6)
    await data.listManagerRequests(1)
    const { url, init } = lastCall()
    expect(url).toBe('/communities/1/manager/requests')
    expect(init.method).toBe('GET')
    expect(init.body).toBe(undefined)
    expect(init.headers).toEqual({ 'X-User-Id': '6' })
  })

  test('S-2 §4, AC-7: changeStatus POSTs {"status": ...} to /requests/{id}/status', async () => {
    data.setCurrentUser(6)
    await data.changeStatus(5, 'In progress')
    const { url, init } = lastCall()
    expect(url).toBe('/requests/5/status')
    expect(init.method).toBe('POST')
    expect(init.headers).toEqual({ 'X-User-Id': '6', 'Content-Type': 'application/json' })
    expect(JSON.parse(init.body)).toEqual({ status: 'In progress' })
  })

  test('S-2 §4, AC-9: reopenRequest POSTs to /requests/{id}/reopen with no body', async () => {
    data.setCurrentUser(1)
    await data.reopenRequest(5)
    const { url, init } = lastCall()
    expect(url).toBe('/requests/5/reopen')
    expect(init.method).toBe('POST')
    expect(init.body).toBe(undefined)
    expect(init.headers).toEqual({ 'X-User-Id': '1' })
  })

  test('S-2 §4, D10, AC-42: followUpRequest POSTs {category, description} to /requests/{id}/follow-ups', async () => {
    data.setCurrentUser(1)
    await data.followUpRequest(5, { category: 'Plumbing', description: 'Leaking again' })
    const { url, init } = lastCall()
    expect(url).toBe('/requests/5/follow-ups')
    expect(init.method).toBe('POST')
    expect(init.headers).toEqual({ 'X-User-Id': '1', 'Content-Type': 'application/json' })
    expect(JSON.parse(init.body)).toEqual({ category: 'Plumbing', description: 'Leaking again' })
  })

  test('S-2 §4, D7, AC-40: listStatusChanges GETs /requests/{id}/status-changes with no body', async () => {
    data.setCurrentUser(1)
    await data.listStatusChanges(5)
    const { url, init } = lastCall()
    expect(url).toBe('/requests/5/status-changes')
    expect(init.method).toBe('GET')
    expect(init.body).toBe(undefined)
    expect(init.headers).toEqual({ 'X-User-Id': '1' })
  })

  test('S-2 §4, D3: a 409 from changeStatus resolves to {ok: false, status, detail}', async () => {
    fetchMock.mockResolvedValueOnce(
      jsonResponse(409, { detail: 'Status must move to In progress first' }, 'Conflict'),
    )
    expect(await data.changeStatus(5, 'Resolved')).toEqual({
      ok: false,
      status: 409,
      detail: 'Status must move to In progress first',
    })
  })
})

describe('results (backend-design §3)', () => {
  test('§4: a success resolves to {ok: true, status, data} with the JSON body', async () => {
    const body = { id: 3, unit_id: 1, method: 'debit', day_of_month: 5, active: true }
    fetchMock.mockResolvedValueOnce(jsonResponse(201, body))
    const result = await data.createSchedule(1, { method: 'debit', day_of_month: 5, token: 't' })
    expect(result).toEqual({ ok: true, status: 201, data: body })
  })

  test('§3: an error resolves to {ok: false, status, detail} with the body\'s detail', async () => {
    fetchMock.mockResolvedValueOnce(jsonResponse(409, { detail: 'Schedule already exists' }, 'Conflict'))
    const result = await data.createSchedule(1, { method: 'debit', day_of_month: 5, token: 't' })
    expect(result).toEqual({ ok: false, status: 409, detail: 'Schedule already exists' })
  })

  test('§3: a 404 keeps the API message "Not found"', async () => {
    fetchMock.mockResolvedValueOnce(jsonResponse(404, { detail: 'Not found' }, 'Not Found'))
    expect(await data.getRequest(999)).toEqual({ ok: false, status: 404, detail: 'Not found' })
  })

  test('5b: an error whose body is not JSON falls back to the status text', async () => {
    fetchMock.mockResolvedValueOnce(
      new Response('<html>gateway</html>', { status: 502, statusText: 'Bad Gateway' }),
    )
    expect(await data.listRequests(1)).toEqual({ ok: false, status: 502, detail: 'Bad Gateway' })
  })

  test('5b: an error whose JSON body has no detail falls back to the status text', async () => {
    fetchMock.mockResolvedValueOnce(jsonResponse(500, { error: 'boom' }, 'Internal Server Error'))
    expect(await data.listRequests(1)).toEqual({
      ok: false,
      status: 500,
      detail: 'Internal Server Error',
    })
  })

  test('5b: an error whose detail is not a string falls back to the status text', async () => {
    fetchMock.mockResolvedValueOnce(
      jsonResponse(422, { detail: [{ msg: 'field required' }] }, 'Unprocessable Entity'),
    )
    expect(await data.runPayments()).toEqual({
      ok: false,
      status: 422,
      detail: 'Unprocessable Entity',
    })
  })

  test('5b: a network failure resolves to status 0, "The server could not be reached"', async () => {
    fetchMock.mockRejectedValueOnce(new TypeError('Failed to fetch'))
    expect(await data.listPayments(1, '2026-12')).toEqual({
      ok: false,
      status: 0,
      detail: 'The server could not be reached',
    })
  })
})

describe('resetStore (5b)', () => {
  test('5b: resetStore is a no-op: no call, and the user is kept', () => {
    data.setCurrentUser(6)
    expect(data.resetStore()).toBe(undefined)
    expect(fetchMock).not.toHaveBeenCalled()
    expect(data.getCurrentUser()).toBe(6)
  })
})


// S-19 D12: the estate export retains the existing shared result/header contract.
describe('S-19 estate summary (AC-60, AC-64, AC-65)', () => {
  test('AC-65: getEstateSummary GETs the unfiltered endpoint as the current caller without a body', async () => {
    data.setCurrentUser(9)
    const body = { as_of: '2026-12-08T12:00:00Z', totals: {}, communities: [], paid_by_month: [] }
    fetchMock.mockResolvedValueOnce(jsonResponse(200, body))
    expect(await data.getEstateSummary()).toEqual({ ok: true, status: 200, data: body })
    expect(lastCall()).toEqual({ url: '/admin/estate-summary', init: {
      method: 'GET', headers: { 'X-User-Id': '9' },
    } })
  })
  test.each([[401, 'Unknown user'], [404, 'Not found'], [500, 'Internal server error']])(
    'AC-60/64: estate %i retains the server detail', async (status, detail) => {
      fetchMock.mockResolvedValueOnce(jsonResponse(status, { detail }))
      expect(await data.getEstateSummary()).toEqual({ ok: false, status, detail })
    },
  )
  test('AC-65: estate network failure uses the shared reachable-server error', async () => {
    fetchMock.mockRejectedValueOnce(new TypeError('Failed to fetch'))
    expect(await data.getEstateSummary()).toEqual({ ok: false, status: 0, detail: 'The server could not be reached' })
  })
})
