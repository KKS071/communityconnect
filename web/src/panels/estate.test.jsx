// Expectations: S-19 D12–D17 and AC-60..65; fixtures use AC-62/63 amounts and ages.
// Only the public App, data wrapper and test fake are used; no chart geometry is asserted.
import { act, cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { afterEach, beforeEach, expect, test, vi } from 'vitest'
import App from '../App.jsx'
import * as data from '../api/data.js'
import { createFakeApi } from '../test/fakeApi.js'

const AS_OF = '2026-12-08T12:00:00Z'
const ESTATE = '/admin/estate-summary'
let api

beforeEach(() => {
  api = createFakeApi()
  api.state.now = AS_OF
  vi.stubGlobal('fetch', api.fetch)
  data.setCurrentUser(null)
})
afterEach(() => { cleanup(); vi.unstubAllGlobals() })
const choose = (id) => fireEvent.change(screen.getByLabelText('User'), { target: { value: String(id) } })
const estateCalls = () => api.state.calls.filter((c) => c.path === ESTATE)
const json = (body, status = 200) => new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json' } })
function deferred() {
  let resolve
  const promise = new Promise((r) => { resolve = r })
  return { promise, resolve }
}
function seed() {
  const rows = [
    [1, 'Open', 0], [1, 'Open', 6], [1, 'Open', 7],
    [1, 'In progress', 29], [1, 'In progress', 30],
    [2, 'In progress', -1], [1, 'Resolved', 100], [3, 'Open', 0],
  ]
  api.state.requests = rows.map(([community_id, status, days], i) => ({
    id: i + 1, community_id, unit_id: community_id === 2 ? 4 : 1,
    status, created_at: new Date(Date.parse(AS_OF) - days * 86400000).toISOString(),
  }))
  api.state.payments = [
    [1, '2026-01', 10000, 'Paid', 'debit'],
    [1, '2026-03', 20000, 'Paid', 'manual'],
    [4, '2026-03', 5000, 'Paid', 'ach'],
    [1, '2026-02', 80000, 'Pending', 'credit'],
    [1, '2026-02', 70000, 'Failed', 'credit'],
    [5, '2025-12', 90000, 'Paid', 'manual'],
  ].map(([unit_id, billing_month, amount_cents, status, method], i) => ({ id: i + 1, unit_id, billing_month, amount_cents, status, method }))
}
async function openAdmin() {
  render(<App />)
  choose(9)
  await screen.findByRole('heading', { name: 'Estate overview' })
  await screen.findByText(/Last updated/)
}
const table = (name) => screen.getByRole('table', { name })
function rowText(name, community) {
  const row = within(table(name)).getAllByRole('row').find((r) => r.textContent.includes(community))
  expect(row).toBeTruthy()
  return within(row).getAllByRole('cell').map((c) => c.textContent)
}
async function summary() {
  return (await api.fetch(ESTATE, { headers: { 'X-User-Id': '9' } })).json()
}

test('AC-65/66: exactly one admin dashboard despite two memberships; non-admin roles never request it', async () => {
  render(<App />)
  for (const id of [1, 6, 8, 7]) {
    choose(id)
    await act(async () => {})
    expect(screen.queryByRole('heading', { name: 'Estate overview' })).toBeNull()
  }
  expect(estateCalls()).toEqual([])
  choose(9)
  await screen.findByText(/Last updated/)
  expect(screen.getAllByRole('heading', { name: 'Estate overview' })).toHaveLength(1)
  expect(screen.getAllByText('Admin').length).toBeGreaterThan(0)
  expect(estateCalls()).toHaveLength(1)
  expect(estateCalls()[0].headers.get('X-User-Id')).toBe('9')
})

test('AC-62/63/65: scoped server values appear in accessible chart-equivalent tables', async () => {
  seed()
  await openAdmin()
  expect(screen.getByText('$350.00')).toBeTruthy()
  expect(screen.getByText(/Last updated/).textContent).toContain(AS_OF)
  expect(rowText('Requests by status', 'Mountain Ridge').filter((v) => /^\d+$/.test(v))).toEqual(['3', '2', '1'])
  expect(rowText('Requests by status', 'Pine Hollow').filter((v) => /^\d+$/.test(v))).toEqual(['0', '1', '0'])
  expect(rowText('Active requests by age', 'Mountain Ridge').filter((v) => /^\d+$/.test(v))).toEqual(['2', '2', '1'])
  expect(rowText('Active requests by age', 'Pine Hollow').filter((v) => /^\d+$/.test(v))).toEqual(['1', '0', '0'])
  const money = within(table('Money recorded as paid by month'))
  for (const [month, amount] of [['2026-01', '$100.00'], ['2026-02', '$0.00'], ['2026-03', '$250.00']]) {
    const row = money.getAllByRole('row').find((r) => r.textContent.includes(month))
    expect(row).toBeTruthy()
    expect(within(row).getByText(amount)).toBeTruthy()
  }
  expect(screen.queryByText('Elm Court')).toBeNull()
  expect(screen.queryByText('$900.00')).toBeNull()
  expect(screen.getByLabelText(/requests by status.*chart|chart.*requests by status/i)).toBeTruthy()
  expect(screen.getByLabelText(/paid.*month.*chart|chart.*paid.*month/i)).toBeTruthy()
})

test('AC-65, D14: community table exposes stored names, units, residents and formatted paid amounts', async () => {
  seed()
  await openAdmin()
  const communityTable = screen.getAllByRole('table').find((t) =>
    /units/i.test(t.textContent) && /residents/i.test(t.textContent))
  expect(communityTable).toBeTruthy()
  const rows = within(communityTable).getAllByRole('row')
  for (const [name, units, residents, paid] of [['Mountain Ridge', '3', '3', '$300.00'], ['Pine Hollow', '1', '1', '$50.00']]) {
    const row = rows.find((r) => r.textContent.includes(name))
    expect(row).toBeTruthy()
    expect(within(row).getAllByRole('cell').map((c) => c.textContent)).toEqual(expect.arrayContaining([units, residents, paid]))
  }
})

test('AC-65, D9/D15: age labels follow changed response bounds', async () => {
  const body = await summary()
  const buckets = [{ min_days: 0, max_days_exclusive: 3, count: 0 }, { min_days: 3, max_days_exclusive: 12, count: 0 }, { min_days: 12, max_days_exclusive: null, count: 0 }]
  body.totals.requests_by_age = buckets
  body.communities.forEach((c) => { c.requests_by_age = buckets })
  vi.stubGlobal('fetch', (url, init) => String(url) === ESTATE ? Promise.resolve(json(body)) : api.fetch(url, init))
  await openAdmin()
  const age = within(table('Active requests by age'))
  for (const label of ['Under 3 days', '3–11 days', '12+ days']) expect(age.getByText(label)).toBeTruthy()
  expect(age.queryByText('Under 7 days')).toBeNull()
})

test('AC-65, D17: zero-data communities retain rows and explicit no-chart states', async () => {
  await openAdmin()
  expect(screen.getByText('No requests yet')).toBeTruthy()
  expect(screen.getByText('No paid payments yet')).toBeTruthy()
  expect(rowText('Requests by status', 'Mountain Ridge').filter((v) => /^\d+$/.test(v))).toEqual(['0', '0', '0'])
  expect(rowText('Active requests by age', 'Pine Hollow').filter((v) => /^\d+$/.test(v))).toEqual(['0', '0', '0'])
  expect(within(table('Money recorded as paid by month')).queryAllByRole('cell')).toEqual([])
  expect(screen.getAllByText('$0.00').length).toBeGreaterThan(0)
})

test('AC-65, D17: a synthetic empty communities response has an explicit state', async () => {
  const body = await summary()
  body.communities = []
  body.totals = { ...body.totals, community_count: 0, unit_count: 0, resident_count: 0 }
  vi.stubGlobal('fetch', () => Promise.resolve(json(body)))
  await openAdmin()
  expect(screen.getByText('No communities to display')).toBeTruthy()
})

test('AC-64/65: Refresh clears old numbers while loading and reads live fake state', async () => {
  seed()
  await openAdmin()
  const pending = deferred()
  vi.stubGlobal('fetch', (url, init) => String(url) === ESTATE ? pending.promise : api.fetch(url, init))
  fireEvent.click(screen.getByRole('button', { name: 'Refresh' }))
  expect(screen.getByText('Loading estate summary')).toBeTruthy()
  expect(screen.queryByText('$350.00')).toBeNull()
  api.state.payments = []
  api.state.now = '2026-12-08T12:01:00Z'
  await act(async () => { pending.resolve(await api.fetch(ESTATE, { headers: { 'X-User-Id': '9' } })) })
  await screen.findByText('No paid payments yet')
  expect(screen.getByText(/Last updated/).textContent).toContain('2026-12-08T12:01:00Z')
  expect(estateCalls()).toHaveLength(2)
})

test('AC-65, D16: loading and failure expose an alert; Retry obtains a fresh summary', async () => {
  const pending = deferred()
  let calls = 0
  vi.stubGlobal('fetch', (url, init) => String(url) === ESTATE && calls++ === 0 ? pending.promise : api.fetch(url, init))
  render(<App />)
  choose(9)
  expect(screen.getByText('Loading estate summary')).toBeTruthy()
  await act(async () => { pending.resolve(json({ detail: 'Internal server error' }, 500)) })
  expect((await screen.findByRole('alert')).textContent).toContain('Internal server error')
  fireEvent.click(screen.getByRole('button', { name: 'Retry' }))
  await screen.findByText(/Last updated/)
  expect(screen.queryByRole('alert')).toBeNull()
  expect(calls).toBe(2)
})

test('AC-65, D16: delayed admin success cannot restore numbers after switching to a resident', async () => {
  seed()
  const pending = deferred()
  const old = await summary()
  vi.stubGlobal('fetch', (url, init) => String(url) === ESTATE ? pending.promise : api.fetch(url, init))
  render(<App />)
  choose(9)
  expect(screen.getByText('Loading estate summary')).toBeTruthy()
  choose(1)
  await act(async () => { pending.resolve(json(old)) })
  expect(screen.queryByRole('heading', { name: 'Estate overview' })).toBeNull()
  expect(screen.queryByText('$350.00')).toBeNull()
})

test('AC-65, D16: an older admin request resolving after a new selection cannot replace the new snapshot', async () => {
  seed()
  const old = await summary()
  const pending = deferred()
  let calls = 0
  vi.stubGlobal('fetch', (url, init) => String(url) === ESTATE && calls++ === 0 ? pending.promise : api.fetch(url, init))
  render(<App />)
  choose(9)
  choose(1)
  api.state.payments = []
  choose(9)
  await screen.findByText('No paid payments yet')
  await act(async () => { pending.resolve(json(old)) })
  expect(screen.getByText('No paid payments yet')).toBeTruthy()
  expect(screen.queryByText('$350.00')).toBeNull()
})
