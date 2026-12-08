// Component tests for the S-2 page parts: the manager's "Community requests" list with its
// "Start work" and "Mark resolved" buttons, and the resident's "Reopen" button and "Status history".
// Each test renders <App/>, chooses a user with the "User" selector and works through the panels.
//
// Expected values come from docs/requirements/backlog.md (AC-7 to AC-10, AC-39 to AC-43) and
// docs/design/S-2.md §4 (routes, messages, ManagerRequestOut, StatusChangeOut), §6 (R1 to R4),
// §7 and §8 (D3 messages, D5 order, D7 history, D9 window, D10 follow-ups). The API is the
// in-memory fake in ../test/fakeApi.js (its header lists what it simplifies); its clock is moved
// with api.state.now, and the window is read from its REOPEN_WINDOW_DAYS, never repeated here.
import { cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { afterEach, beforeEach, describe, expect, test, vi } from 'vitest'
import App from '../App.jsx'
import * as data from '../api/data.js'
import { REOPEN_WINDOW_DAYS, createFakeApi } from '../test/fakeApi.js'
import Message from './Message.jsx'

const R1 = 1 // resident of Mountain Ridge (community 1), unit "12"
const R2 = 2 // resident of Pine Hollow (community 2), unit "3"
const R3 = 3 // resident of Mountain Ridge, unit "20"
const R5 = 5 // resident of Mountain Ridge, unit "14"
const M1 = 6 // manager of Mountain Ridge (1) and Pine Hollow (2)
const M2 = 7 // manager of Elm Court (3) only

const DAY_MS = 24 * 60 * 60 * 1000
const RESOLVED_AT = '2026-12-02T10:00:00Z'

let api

beforeEach(() => {
  api = createFakeApi()
  vi.stubGlobal('fetch', api.fetch)
  data.setCurrentUser(null)
})

afterEach(() => {
  cleanup()
  vi.unstubAllGlobals()
})

function chooseUser(id) {
  fireEvent.change(screen.getByLabelText('User'), { target: { value: String(id) } })
}

function region(name) {
  return screen.getByRole('region', { name })
}

function alerts(container) {
  return within(container)
    .queryAllByRole('alert')
    .map((a) => a.textContent)
}

function plusMs(iso, ms) {
  return new Date(Date.parse(iso) + ms).toISOString()
}

const idOf = (item) => item.textContent.match(/^#(\d+)/)[1]

// A resident submits a request through the "New request" form; returns its id as shown.
async function submitAs(user, community, category, description) {
  chooseUser(user)
  const resident = region(`resident in community ${community}`)
  const f = within(resident).getByRole('form', { name: 'New request' })
  fireEvent.change(within(f).getByRole('combobox'), { target: { value: category } })
  fireEvent.change(within(f).getByRole('textbox'), { target: { value: description } })
  fireEvent.click(within(f).getByRole('button', { name: 'Submit request' }))
  const list = await within(resident).findByRole('list', { name: 'My requests' })
  return idOf(within(list).getAllByRole('listitem')[0])
}

async function managerItems(container) {
  const list = await within(container).findByRole('list', { name: 'Community requests' })
  return within(list).getAllByRole('listitem')
}

async function managerRow(container, id) {
  const item = (await managerItems(container)).find((li) => idOf(li) === id)
  expect(item).toBeTruthy()
  return item
}

async function residentRow(container, id) {
  const list = await within(container).findByRole('list', { name: 'My requests' })
  const item = within(list)
    .getAllByRole('listitem')
    .find((li) => idOf(li) === id)
  expect(item).toBeTruthy()
  return item
}

// M1 presses a row's button in Mountain Ridge and waits for the row to show the new status.
async function managerMoves(id, button, status) {
  chooseUser(M1)
  const manager = region('manager in community 1')
  fireEvent.click(within(await managerRow(manager, id)).getByRole('button', { name: button }))
  await waitFor(async () => expect(within(await managerRow(manager, id)).getByText(status)).toBeTruthy())
  return manager
}

// R1's request, moved by M1 to Resolved at RESOLVED_AT (S-2 R2: Open → In progress → Resolved).
async function resolvedRequest() {
  api.state.now = '2026-12-01T09:00:00Z'
  const id = await submitAs(R1, 1, 'Plumbing', 'Leak under the sink')
  await managerMoves(id, 'Start work', 'In progress')
  api.state.now = RESOLVED_AT
  await managerMoves(id, 'Mark resolved', 'Resolved')
  return id
}

async function reopenAs(id) {
  chooseUser(R1)
  const resident = region('resident in community 1')
  fireEvent.click(within(await residentRow(resident, id)).getByRole('button', { name: 'Reopen' }))
  return resident
}

describe('manager list (S-2 §4, D5; AC-39)', () => {
  beforeEach(() => {
    render(<App />)
  })

  test('S-2 §4: M1 sees R1\'s request in "Community requests" with "Mountain Ridge · unit 12"', async () => {
    const id = await submitAs(R1, 1, 'Plumbing', 'Leak under the sink')
    chooseUser(M1)
    const manager = region('manager in community 1')
    const row = await managerRow(manager, id)
    expect(row.textContent).toContain(`#${id} Plumbing: Leak under the sink`)
    expect(within(row).getByText('Open')).toBeTruthy()
    // ManagerRequestOut community_name and unit_label (S-3, E-3: every row names its community).
    expect(row.textContent).toContain('Mountain Ridge · unit 12')
    expect(alerts(manager)).toEqual([])
  })

  test('AC-39: oldest Open first, then In progress; Pine Hollow\'s request is not shown', async () => {
    api.state.now = '2026-12-03T09:00:00Z'
    const dec3 = await submitAs(R1, 1, 'Plumbing', 'Open from December 3')
    api.state.now = '2026-12-01T09:00:00Z'
    const dec1 = await submitAs(R3, 1, 'Electrical', 'Open from December 1')
    api.state.now = '2026-11-20T09:00:00Z'
    const nov20 = await submitAs(R5, 1, 'Pool', 'In progress from November 20')
    api.state.now = '2026-11-01T09:00:00Z'
    const pine = await submitAs(R2, 2, 'Other', 'Pine Hollow from November 1')
    api.state.now = '2026-12-04T09:00:00Z'
    await managerMoves(nov20, 'Start work', 'In progress')

    const manager = region('manager in community 1')
    await waitFor(async () =>
      expect((await managerItems(manager)).map(idOf)).toEqual([dec1, dec3, nov20]),
    )
    expect(manager.textContent).not.toContain('Pine Hollow from November 1')
    // D5: units of other communities the caller manages are listed only under their own community.
    const pineHollow = region('manager in community 2')
    expect((await managerItems(pineHollow)).map(idOf)).toEqual([pine])
  })

  test('S-2 D5: a community with no requests shows "No requests yet."', async () => {
    chooseUser(M1)
    const pineHollow = region('manager in community 2')
    expect(await within(pineHollow).findByText('No requests yet.')).toBeTruthy()
    expect(within(pineHollow).queryByRole('list', { name: 'Community requests' })).toBe(null)
    expect(alerts(pineHollow)).toEqual([])
  })
})

describe('manager moves a request forward (S-2 R2, D3; AC-7, AC-8)', () => {
  beforeEach(() => {
    render(<App />)
  })

  test('AC-7: "Start work" sets In progress, and R1\'s request list then shows In progress', async () => {
    const id = await submitAs(R1, 1, 'Plumbing', 'Leak under the sink')
    const manager = await managerMoves(id, 'Start work', 'In progress')
    expect(alerts(manager)).toEqual([])

    chooseUser(R1)
    const resident = region('resident in community 1')
    await waitFor(async () =>
      expect(within(await residentRow(resident, id)).getByText('In progress')).toBeTruthy(),
    )
  })

  test('S-2 R2: "Mark resolved" on an In progress request sets Resolved, with no further button', async () => {
    const id = await submitAs(R1, 1, 'Plumbing', 'Leak under the sink')
    await managerMoves(id, 'Start work', 'In progress')
    const manager = await managerMoves(id, 'Mark resolved', 'Resolved')
    const row = await managerRow(manager, id)
    expect(within(row).queryAllByRole('button')).toEqual([])
    expect(alerts(manager)).toEqual([])
  })

  test('AC-8 (UI): an Open request offers "Start work" and no "Mark resolved"', async () => {
    const id = await submitAs(R1, 1, 'Plumbing', 'Leak under the sink')
    chooseUser(M1)
    const row = await managerRow(region('manager in community 1'), id)
    expect(within(row).getAllByRole('button').map((b) => b.textContent)).toEqual(['Start work'])
  })

  test('AC-8: changeStatus(Resolved) on an Open request shows "Status must move to In progress first" and it stays Open', async () => {
    const id = await submitAs(R1, 1, 'Plumbing', 'Leak under the sink')
    chooseUser(M1)
    const result = await data.changeStatus(id, 'Resolved')
    expect(result).toEqual({ ok: false, status: 409, detail: 'Status must move to In progress first' })
    const shown = render(<Message result={result} />)
    expect(within(shown.container).getByRole('alert').textContent).toBe(
      'Status must move to In progress first',
    )

    chooseUser(R1)
    chooseUser(M1)
    const row = await managerRow(region('manager in community 1'), id)
    expect(within(row).getByText('Open')).toBeTruthy()
  })

  test('AC-10: M2 (Elm Court only) does not see R1\'s request, and changing it gives "Not found"', async () => {
    const id = await submitAs(R1, 1, 'Plumbing', 'Leak under the sink')
    chooseUser(M2)
    const elm = region('manager in community 3')
    expect(await within(elm).findByText('No requests yet.')).toBeTruthy()
    expect(await data.changeStatus(id, 'In progress')).toEqual({ ok: false, status: 404, detail: 'Not found' })

    chooseUser(R1)
    const resident = region('resident in community 1')
    expect(within(await residentRow(resident, id)).getByText('Open')).toBeTruthy()
  })

  test('AC-43: R1 gets no status buttons, and setting the status directly gives "Not found"', async () => {
    const id = await submitAs(R1, 1, 'Plumbing', 'Leak under the sink')
    const resident = region('resident in community 1')
    expect(within(resident).queryByRole('button', { name: 'Start work' })).toBe(null)
    expect(within(resident).queryByRole('button', { name: 'Mark resolved' })).toBe(null)
    expect(await data.changeStatus(id, 'Resolved')).toEqual({ ok: false, status: 404, detail: 'Not found' })

    chooseUser(M1)
    const row = await managerRow(region('manager in community 1'), id)
    expect(within(row).getByText('Open')).toBeTruthy()
  })
})

describe('resident reopens (S-2 R4, D9; AC-9, AC-41)', () => {
  beforeEach(() => {
    render(<App />)
  })

  test('AC-9: R1 sees "Reopen" on a Resolved request, and reopening it shows Open', async () => {
    const id = await resolvedRequest()
    api.state.now = plusMs(RESOLVED_AT, DAY_MS)
    chooseUser(R1)
    const resident = region('resident in community 1')
    const row = await residentRow(resident, id)
    expect(within(row).getByText('Resolved')).toBeTruthy()

    await reopenAs(id)
    await waitFor(async () => expect(within(await residentRow(resident, id)).getByText('Open')).toBeTruthy())
    expect(within(await residentRow(resident, id)).queryByRole('button', { name: 'Reopen' })).toBe(null)
    expect(alerts(resident)).toEqual([])
  })

  test('AC-9, §7 edge case: one second before REOPEN_WINDOW_DAYS have passed, reopening still works', async () => {
    const id = await resolvedRequest()
    api.state.now = plusMs(RESOLVED_AT, REOPEN_WINDOW_DAYS * DAY_MS - 1000)
    const resident = await reopenAs(id)
    await waitFor(async () => expect(within(await residentRow(resident, id)).getByText('Open')).toBeTruthy())
    expect(alerts(resident)).toEqual([])
  })

  test('AC-41, §7 edge case: exactly REOPEN_WINDOW_DAYS after the resolve, it shows "Reopen window has passed" and stays Resolved', async () => {
    const id = await resolvedRequest()
    api.state.now = plusMs(RESOLVED_AT, REOPEN_WINDOW_DAYS * DAY_MS)
    const resident = await reopenAs(id)
    await waitFor(() => expect(alerts(resident)).toEqual(['Reopen window has passed']))
    expect(within(await residentRow(resident, id)).getByText('Resolved')).toBeTruthy()
  })

  test('AC-41: well after the window, it shows "Reopen window has passed" and stays Resolved', async () => {
    const id = await resolvedRequest()
    api.state.now = plusMs(RESOLVED_AT, (REOPEN_WINDOW_DAYS + 30) * DAY_MS)
    const resident = await reopenAs(id)
    await waitFor(() => expect(alerts(resident)).toEqual(['Reopen window has passed']))
    expect(within(await residentRow(resident, id)).getByText('Resolved')).toBeTruthy()
  })

  test('AC-42: after the window, a follow-up is a new Open request that M1 sees linked to the old one', async () => {
    const id = await resolvedRequest()
    api.state.now = plusMs(RESOLVED_AT, REOPEN_WINDOW_DAYS * DAY_MS)
    chooseUser(R1)
    const created = await data.followUpRequest(id, { category: 'Plumbing', description: 'Leaking again' })
    expect(created.ok).toBe(true)
    expect(created.status).toBe(201)
    const newId = String(created.data.id)

    chooseUser(M1)
    chooseUser(R1)
    const resident = region('resident in community 1')
    const mine = await residentRow(resident, newId)
    expect(mine.textContent).toContain('Plumbing: Leaking again')
    expect(within(mine).getByText('Open')).toBeTruthy()

    chooseUser(M1)
    const row = await managerRow(region('manager in community 1'), newId)
    expect(row.textContent).toContain(`follow-up to #${id}`)
  })
})

describe('status history (S-2 D6, D7; AC-40)', () => {
  test('AC-40: after "Start work", Look up shows "Status history" with "Open → In progress" "by the manager" and its date', async () => {
    render(<App />)
    api.state.now = '2026-12-01T09:00:00Z'
    const id = await submitAs(R1, 1, 'Plumbing', 'Leak under the sink')
    api.state.now = '2026-12-02T14:30:00Z'
    await managerMoves(id, 'Start work', 'In progress')

    chooseUser(R1)
    const resident = region('resident in community 1')
    const f = within(resident).getByRole('form', { name: 'Look up a request' })
    fireEvent.change(within(f).getByLabelText('Request id'), { target: { value: id } })
    fireEvent.click(within(f).getByRole('button', { name: 'Look up' }))

    const history = await within(resident).findByRole('list', { name: 'Status history' })
    const items = within(history).getAllByRole('listitem')
    expect(items.length).toBe(1)
    expect(items[0].textContent).toContain('Open → In progress')
    expect(items[0].textContent).toContain('by the manager')
    expect(items[0].textContent).toContain('2026-12-02')
    expect(alerts(resident)).toEqual([])
  })

  test('S-2 D6: an Open request with no change shows no "Status history" list', async () => {
    render(<App />)
    const id = await submitAs(R1, 1, 'Plumbing', 'Leak under the sink')
    const resident = region('resident in community 1')
    const f = within(resident).getByRole('form', { name: 'Look up a request' })
    fireEvent.change(within(f).getByLabelText('Request id'), { target: { value: id } })
    fireEvent.click(within(f).getByRole('button', { name: 'Look up' }))
    await within(resident).findByLabelText('Looked-up request')
    expect(within(resident).queryByRole('list', { name: 'Status history' })).toBe(null)
  })
})
