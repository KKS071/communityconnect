// SchedulePanel and errors from GET /communities/{community_id}/payment-schedules/mine
// (handout 5c, contract check finding 2).
// Sources: docs/backend-design.md §3 (every error body is {"detail": "<message>"}) and §4 (this
// route returns 401, and 404 for "not a resident, or no schedule"); S-6 D22 (GET .../mine with
// no schedule is 404 "Not found", the normal "no schedule yet" answer) and AC-18 (a resident
// creates a schedule). The network-failure text is the data module's (web/src/api/data.js).
import { cleanup, render, screen } from '@testing-library/react'
import { afterEach, beforeEach, expect, test, vi } from 'vitest'
import * as data from '../api/data.js'
import SchedulePanel from './SchedulePanel.jsx'

const MINE = '/communities/1/payment-schedules/mine'

function jsonResponse(status, body, statusText = '') {
  return new Response(JSON.stringify(body), {
    status,
    statusText,
    headers: { 'Content-Type': 'application/json' },
  })
}

let calls

function stubFetch(handler) {
  calls = []
  vi.stubGlobal(
    'fetch',
    vi.fn(async (url, init) => {
      calls.push({ url: String(url), init })
      return handler(String(url), init)
    }),
  )
}

beforeEach(() => {
  data.setCurrentUser(1)
})

afterEach(() => {
  cleanup()
  vi.unstubAllGlobals()
  data.setCurrentUser(null)
})

test('S-6 D22, AC-18: a 404 from GET .../mine shows the create form and no alert', async () => {
  stubFetch(() => jsonResponse(404, { detail: 'Not found' }, 'Not Found'))
  render(<SchedulePanel communityId={1} />)
  expect(await screen.findByRole('form', { name: 'New schedule' })).toBeTruthy()
  expect(screen.getByRole('button', { name: 'Create schedule' })).toBeTruthy()
  expect(screen.queryAllByRole('alert')).toEqual([])
  expect(calls.map((c) => c.url)).toEqual([MINE])
  expect(calls[0].init.method).toBe('GET')
})

test('backend-design §3: a 500 from GET .../mine shows its detail in an alert', async () => {
  stubFetch(() => jsonResponse(500, { detail: 'Internal server error' }, 'Internal Server Error'))
  render(<SchedulePanel communityId={1} />)
  const alert = await screen.findByRole('alert')
  expect(alert.textContent).toBe('Internal server error')
  expect(screen.getAllByRole('alert')).toHaveLength(1)
  expect(screen.queryByLabelText('My schedule')).toBeNull()
  expect(calls.map((c) => c.url)).toEqual([MINE])
})

test('contract check finding 2: a network failure on GET .../mine shows an alert', async () => {
  stubFetch(() => Promise.reject(new TypeError('Failed to fetch')))
  render(<SchedulePanel communityId={1} />)
  const alert = await screen.findByRole('alert')
  expect(alert.textContent).toBe('The server could not be reached')
  expect(screen.getAllByRole('alert')).toHaveLength(1)
  expect(screen.queryByLabelText('My schedule')).toBeNull()
  expect(calls.map((c) => c.url)).toEqual([MINE])
})
