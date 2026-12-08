// Component tests for the page (S-1 FA-1; S-6 FA-1, FA-2, D36, D37). Each test renders <App/>,
// chooses a user with the "User" selector and works through the panels as a person would.
// Expected values come from S-1 §4 and D1 to D21, and S-6 §4, D1, D21 to D25, D34, D36, D37.
//
// Since handout 5b the data module calls the API with fetch. These tests install an in-memory
// fake of the eight contract routes (docs/backend-design.md §4; ../test/fakeApi.js, whose header
// lists its simplifications) as the global fetch, so the flows run without a server.
//
// Since AGENT-106 the page uses native form controls: "Request id" is <input type="number">, "Day"
// is a <select> of 1 to 28 (S-6 D1), "Month" and "Billing month" are <input type="month">, and
// "Run date (demo)" is <input type="date">. The tests find each field by its label and enter only
// values the control accepts. Values a control cannot hold (day 29, month "2026-13", a run date
// like "5 December") are refused by the server, and those server rules stay tested in
// tests/test_models.py, tests/test_s6_payments.py and tests/api/test_contract_errors_api.py.
import { cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { afterEach, beforeEach, describe, expect, test, vi } from 'vitest'
import App from '../App.jsx'
import * as data from '../api/data.js'
import { createFakeApi } from '../test/fakeApi.js'

const R1 = 1 // resident of Mountain Ridge (community 1), unit "12"
const R3 = 3 // another resident of Mountain Ridge, unit "20"
const M1 = 6 // manager of Mountain Ridge (1) and Pine Hollow (2)
const B1 = 8 // board member of Mountain Ridge

// A far-future run date: a schedule created today is due on it under S-6 D25 (the date with its
// day must be strictly after the schedule's created_at date), whatever day the tests run.
const RUN_MONTH = '2099-01'
const RUN_DATE = '2099-01-05'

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
  fireEvent.change(screen.getByLabelText('User'), { target: { value: id === null ? '' : String(id) } })
}

function region(name) {
  return screen.getByRole('region', { name })
}

function form(container, name) {
  return within(container).getByRole('form', { name })
}

function type(input, value) {
  fireEvent.change(input, { target: { value } })
}

function alerts(container) {
  return within(container)
    .queryAllByRole('alert')
    .map((a) => a.textContent)
}

async function submitRequest(resident, category, description) {
  const f = form(resident, 'New request')
  fireEvent.change(within(f).getByRole('combobox'), { target: { value: category } })
  type(within(f).getByRole('textbox'), description)
  fireEvent.click(within(f).getByRole('button', { name: 'Submit request' }))
}

async function createSchedule(resident, method, day, token) {
  const f = await within(resident).findByRole('form', { name: 'New schedule' })
  fireEvent.change(within(f).getByLabelText('Method'), { target: { value: method } })
  fireEvent.change(within(f).getByLabelText('Day'), { target: { value: String(day) } })
  type(within(f).getByLabelText('Payment token'), token)
  fireEvent.click(within(f).getByRole('button', { name: 'Create schedule' }))
}

async function showPayments(container, month) {
  const f = form(container, 'Payment history')
  type(within(f).getByLabelText('Month'), month)
  fireEvent.click(within(f).getByRole('button', { name: 'Show payments' }))
}

async function recordManual(manager, unitLabel, month) {
  const f = form(manager, 'Manual payment')
  const unit = within(f).getByLabelText('Unit')
  const option = within(unit)
    .getAllByRole('option')
    .find((o) => o.textContent === unitLabel)
  fireEvent.change(unit, { target: { value: option.value } })
  type(within(f).getByLabelText('Billing month'), month)
  fireEvent.click(within(f).getByRole('button', { name: 'Record manual payment' }))
}

async function startRun(manager, date) {
  const f = form(manager, 'Payment run')
  type(within(f).getByLabelText('Run date (demo)'), date)
  fireEvent.click(within(f).getByRole('button', { name: 'Start payment run' }))
}

async function tableRows(container) {
  const table = await within(container).findByRole('table', { name: 'Payments' })
  return within(table)
    .getAllByRole('row')
    .slice(1)
    .map((row) => within(row).getAllByRole('cell').map((c) => c.textContent))
}

describe('no user chosen (S-1 FA-1, D1)', () => {
  test('FA-1: the page asks for a user and shows no panel', () => {
    render(<App />)
    expect(screen.getByText('Choose a user to start.')).toBeTruthy()
    expect(screen.queryAllByRole('region').length).toBe(0)
  })

  test('FA-1: choosing a user and then no user shows the prompt again', async () => {
    render(<App />)
    chooseUser(R1)
    expect(screen.queryByText('Choose a user to start.')).toBe(null)
    chooseUser(null)
    expect(screen.getByText('Choose a user to start.')).toBeTruthy()
  })
})

describe('resident: maintenance requests (S-1 AC-1 to AC-6, FA-1)', () => {
  test('AC-1, AC-4: a submitted request appears in My requests with status Open', async () => {
    render(<App />)
    chooseUser(R1)
    const resident = region('resident in community 1')
    expect(within(resident).getByRole('heading', { name: 'Maintenance requests — Mountain Ridge' })).toBeTruthy()
    expect(await within(resident).findByText('No requests yet.')).toBeTruthy()

    await submitRequest(resident, 'Electrical', '  Hallway light is out  ')

    const list = await within(resident).findByRole('list', { name: 'My requests' })
    const items = within(list).getAllByRole('listitem').map((li) => li.textContent)
    expect(items.length).toBe(1)
    // AC-1 requires the date; approved quick fix from the production-readiness review.
    // The fake sets created_at from the clock, so the shown date is today's UTC date (YYYY-MM-DD).
    const createdAt = api.state.requests[0].created_at
    const today = new Date().toISOString().slice(0, 10)
    expect(createdAt.slice(0, 10)).toBe(today)
    // S-1 D9: the description is stored trimmed; a new request is Open.
    expect(items[0]).toMatch(new RegExp(`^#\\d+ Electrical: Hallway light is out — Open ${today}$`))
    expect(within(list).getByRole('listitem').querySelector('time').getAttribute('dateTime')).toBe(createdAt)
    expect(alerts(resident)).toEqual([])
    // The description box is cleared after a successful submit.
    expect(within(form(resident, 'New request')).getByRole('textbox').value).toBe('')
  })

  test('AC-2 (S-1 §4): a blank description is refused with "Description is required"', async () => {
    render(<App />)
    chooseUser(R1)
    const resident = region('resident in community 1')
    await submitRequest(resident, 'Plumbing', '   ')
    await waitFor(() => expect(alerts(resident)).toEqual(['Description is required']))
    expect(within(resident).getByText('No requests yet.')).toBeTruthy()
  })

  test('S-1 §4: looking up my own request shows it', async () => {
    render(<App />)
    chooseUser(R1)
    const resident = region('resident in community 1')
    await submitRequest(resident, 'Pool', 'Pool gate does not latch')
    const list = await within(resident).findByRole('list', { name: 'My requests' })
    const id = within(list).getAllByRole('listitem')[0].textContent.match(/^#(\d+)/)[1]

    const f = form(resident, 'Look up a request')
    type(within(f).getByLabelText('Request id'), id)
    fireEvent.click(within(f).getByRole('button', { name: 'Look up' }))

    const shown = await within(resident).findByLabelText('Looked-up request')
    expect(shown.textContent).toBe(`#${id} Pool: Pool gate does not latch — Open`)
  })

  test('S-1 D3: looking up a missing request id shows "Not found"', async () => {
    render(<App />)
    chooseUser(R1)
    const resident = region('resident in community 1')
    const f = form(resident, 'Look up a request')
    type(within(f).getByLabelText('Request id'), '999')
    fireEvent.click(within(f).getByRole('button', { name: 'Look up' }))
    await waitFor(() => expect(alerts(resident)).toEqual(['Not found']))
    expect(within(resident).queryByLabelText('Looked-up request')).toBe(null)
  })

  test("S-1 D2, D3: a neighbour's request looks the same as a missing one", async () => {
    render(<App />)
    chooseUser(R1)
    const mine = region('resident in community 1')
    await submitRequest(mine, 'Other', 'Noise from the roof')
    const list = await within(mine).findByRole('list', { name: 'My requests' })
    const id = within(list).getAllByRole('listitem')[0].textContent.match(/^#(\d+)/)[1]

    chooseUser(R3)
    const neighbour = region('resident in community 1')
    expect(await within(neighbour).findByText('No requests yet.')).toBeTruthy()
    const f = form(neighbour, 'Look up a request')
    type(within(f).getByLabelText('Request id'), id)
    fireEvent.click(within(f).getByRole('button', { name: 'Look up' }))
    await waitFor(() => expect(alerts(neighbour)).toEqual(['Not found']))
  })
})

describe('resident: payment schedule (S-6 AC-18, FA-1)', () => {
  test('AC-18: creating a debit schedule on day 5 shows it, never the token', async () => {
    render(<App />)
    chooseUser(R1)
    const resident = region('resident in community 1')
    await createSchedule(resident, 'debit', 5, 'pm_card_visa')

    const shown = await within(resident).findByLabelText('My schedule')
    expect(shown.textContent).toBe('Scheduled: day 5 of each month, debit')
    // INV-8: the token is never shown.
    expect(document.body.textContent).not.toContain('pm_card_visa')
    // D22: a unit has at most one schedule, so the create form is gone.
    expect(within(resident).queryByRole('form', { name: 'New schedule' })).toBe(null)
  })

  test('AC-18: the schedule is still shown, and cannot be created again, after choosing the user again', async () => {
    render(<App />)
    chooseUser(R1)
    await createSchedule(region('resident in community 1'), 'ach', 12, 'pm_test_ach')
    await screen.findByLabelText('My schedule')

    chooseUser(M1)
    chooseUser(R1)
    const shown = await screen.findByLabelText('My schedule')
    expect(shown.textContent).toBe('Scheduled: day 12 of each month, ach')
    expect(screen.queryByRole('form', { name: 'New schedule' })).toBe(null)
    expect(document.body.textContent).not.toContain('pm_test_ach')
  })

  // Replaces "S-6 D21: day 29 is refused with 'Day must be 1 to 28'": the Day select cannot hold
  // 29. The server rule (D21, "Day must be 1 to 28") stays tested in tests/test_models.py,
  // tests/test_s6_payments.py and tests/api/test_contract_errors_api.py.
  test('S-6 D1: the Day select offers exactly the days 1 to 28', async () => {
    render(<App />)
    chooseUser(R1)
    const resident = region('resident in community 1')
    const f = await within(resident).findByRole('form', { name: 'New schedule' })
    const day = within(f).getByLabelText('Day')
    expect(day.tagName).toBe('SELECT')
    const expected = Array.from({ length: 28 }, (_, i) => String(i + 1))
    expect(within(day).getAllByRole('option').map((o) => o.value)).toEqual(expected)
    expect(within(day).getAllByRole('option').map((o) => o.textContent)).toEqual(expected)
  })

  test('S-6 D21: a whitespace-only token is refused with "Token is required"', async () => {
    render(<App />)
    chooseUser(R1)
    const resident = region('resident in community 1')
    await createSchedule(resident, 'debit', 5, '   ')
    await waitFor(() => expect(alerts(resident)).toEqual(['Token is required']))
    expect(within(resident).queryByLabelText('My schedule')).toBe(null)
  })
})

describe('resident: payment history (S-6 AC-19 to AC-22, D8, FA-1)', () => {
  test('S-6 §4: a month with no payments shows "No payments for 2026-11."', async () => {
    render(<App />)
    chooseUser(R1)
    const resident = region('resident in community 1')
    await showPayments(resident, '2026-11')
    expect(await within(resident).findByText('No payments for 2026-11.')).toBeTruthy()
    expect(within(resident).queryByRole('table', { name: 'Payments' })).toBe(null)
  })

  // Replaces 'month "2026-13" is refused with "Invalid month"': a type="month" control cannot hold
  // "2026-13", but it can be left empty, which the server refuses with the same message. Month
  // "2026-13" itself stays tested in tests/test_s6_payments.py and tests/api/test_contract_errors_api.py.
  test('S-6 §4: an empty month is refused with "Invalid month"', async () => {
    render(<App />)
    chooseUser(R1)
    const resident = region('resident in community 1')
    expect(within(form(resident, 'Payment history')).getByLabelText('Month').type).toBe('month')
    await showPayments(resident, '')
    await waitFor(() => expect(alerts(resident)).toEqual(['Invalid month']))
    expect(within(resident).queryByRole('table', { name: 'Payments' })).toBe(null)
  })

  test("AC-19, D8: a resident sees only their own unit's payments", async () => {
    render(<App />)
    chooseUser(M1)
    const manager = region('manager in community 1')
    await recordManual(manager, '12', '2026-12')
    await within(manager).findByText('Recorded: 2026-12, Paid')
    await recordManual(manager, '20', '2026-12')
    await within(manager).findAllByText('Recorded: 2026-12, Paid')

    chooseUser(R1)
    const resident = region('resident in community 1')
    await showPayments(resident, '2026-12')
    expect(await tableRows(resident)).toEqual([['12', '2026-12', '$185.00', 'manual', 'Paid', '1']])
  })
})

describe('manager: manual payment (S-6 D37, FA-2)', () => {
  test('D37: recording unit 12 for 2026-12 shows "Recorded: 2026-12, Paid"', async () => {
    render(<App />)
    chooseUser(M1)
    const manager = region('manager in community 1')
    expect(within(manager).getByRole('heading', { name: 'Manager' })).toBeTruthy()
    await recordManual(manager, '12', '2026-12')
    expect(await within(manager).findByText('Recorded: 2026-12, Paid')).toBeTruthy()
    expect(alerts(manager)).toEqual([])
  })

  test('D37, R1: recording the same unit and month again shows "Payment already recorded"', async () => {
    render(<App />)
    chooseUser(M1)
    const manager = region('manager in community 1')
    await recordManual(manager, '12', '2026-12')
    await within(manager).findByText('Recorded: 2026-12, Paid')
    await recordManual(manager, '12', '2026-12')
    await waitFor(() => expect(alerts(manager)).toEqual(['Payment already recorded']))
    expect(within(manager).queryByText('Recorded: 2026-12, Paid')).toBe(null)
  })

  test('D37: in Pine Hollow, which has no dues set, it shows "Dues are not set"', async () => {
    render(<App />)
    chooseUser(M1)
    const pine = region('manager in community 2')
    await recordManual(pine, '3', '2026-12')
    await waitFor(() => expect(alerts(pine)).toEqual(['Dues are not set']))
  })

  // Replaces 'billing month "2026-13" is refused with "Invalid billing month"': a type="month"
  // control cannot hold "2026-13", but it can be left empty, which the server refuses with the same
  // message. Billing month "2026-13" itself stays tested in tests/test_models.py and
  // tests/api/test_contract_errors_api.py.
  test('D37: an empty billing month is refused with "Invalid billing month"', async () => {
    render(<App />)
    chooseUser(M1)
    const manager = region('manager in community 1')
    expect(within(form(manager, 'Manual payment')).getByLabelText('Billing month').type).toBe('month')
    await recordManual(manager, '12', '')
    await waitFor(() => expect(alerts(manager)).toEqual(['Invalid billing month']))
  })

  test('D8, D23: the payments table shows the recorded row (unit 12, $185.00, Paid)', async () => {
    render(<App />)
    chooseUser(M1)
    const manager = region('manager in community 1')
    await recordManual(manager, '12', '2026-12')
    await within(manager).findByText('Recorded: 2026-12, Paid')
    await showPayments(manager, '2026-12')
    expect(await tableRows(manager)).toEqual([['12', '2026-12', '$185.00', 'manual', 'Paid', '1']])
  })
})

describe('manager: payment run, demo mode (S-6 D36, D25, D34, FA-2)', () => {
  async function residentSchedules(method) {
    chooseUser(R1)
    await createSchedule(region('resident in community 1'), method, 5, 'pm_card_visa')
    await screen.findByLabelText('My schedule')
    chooseUser(M1)
    return region('manager in community 1')
  }

  test('D36, D25: a due debit schedule is charged: "Charged 1, failed 0, skipped 0"', async () => {
    render(<App />)
    const manager = await residentSchedules('debit')
    await startRun(manager, RUN_DATE)
    expect(await within(manager).findByText('Charged 1, failed 0, skipped 0')).toBeTruthy()

    await showPayments(manager, RUN_MONTH)
    expect(await tableRows(manager)).toEqual([['12', RUN_MONTH, '$185.00', 'debit', 'Paid', '1']])
  })

  test('D25: before the schedule day nothing is due: "Charged 0, failed 0, skipped 0"', async () => {
    render(<App />)
    const manager = await residentSchedules('debit')
    await startRun(manager, '2099-01-04')
    expect(await within(manager).findByText('Charged 0, failed 0, skipped 0')).toBeTruthy()
    await showPayments(manager, RUN_MONTH)
    expect(await within(manager).findByText(`No payments for ${RUN_MONTH}.`)).toBeTruthy()
  })

  test('D25, D16: a month already Paid is skipped: "Charged 0, failed 0, skipped 1"', async () => {
    render(<App />)
    const manager = await residentSchedules('debit')
    await recordManual(manager, '12', RUN_MONTH)
    await within(manager).findByText(`Recorded: ${RUN_MONTH}, Paid`)
    await startRun(manager, RUN_DATE)
    expect(await within(manager).findByText('Charged 0, failed 0, skipped 1')).toBeTruthy()
  })

  test('D34: an ach schedule is not charged or counted: "Charged 0, failed 0, skipped 0"', async () => {
    render(<App />)
    const manager = await residentSchedules('ach')
    await startRun(manager, RUN_DATE)
    expect(await within(manager).findByText('Charged 0, failed 0, skipped 0')).toBeTruthy()
  })

  // Replaces 'D36: an invalid run date is refused with "Invalid date"': the run date control is
  // type="date", so text like "5 December" cannot be entered. The server rule (D36, "Invalid date")
  // stays tested in tests/test_models.py and tests/api/test_contract_errors_api.py.
  test('D36: the run date is a date control; left empty, the run is sent without today', async () => {
    render(<App />)
    chooseUser(M1)
    const manager = region('manager in community 1')
    const date = within(form(manager, 'Payment run')).getByLabelText('Run date (demo)')
    expect(date.type).toBe('date')
    expect(date.value).toBe('')
    fireEvent.click(within(form(manager, 'Payment run')).getByRole('button', { name: 'Start payment run' }))
    // D25: with no schedules nothing is due, charged, failed or skipped.
    expect(await within(manager).findByText('Charged 0, failed 0, skipped 0')).toBeTruthy()
    expect(alerts(manager)).toEqual([])
    const runs = api.state.calls.filter((c) => c.method === 'POST' && c.path === '/payment-runs')
    expect(runs.length).toBe(1)
    // D36: without a date the server uses its own UTC date, so the body carries no `today`.
    expect(JSON.parse(runs[0].body)).toEqual({})
  })
})

describe('roles (S-6 OQ4, D7; S-1 FA-1)', () => {
  test('OQ4: B1, a board member, sees the board-member note and no panel', () => {
    render(<App />)
    chooseUser(B1)
    const board = region('board_member in community 1')
    expect(within(board).getByText('Your role (board_member) has nothing to do here (S-6 OQ4).')).toBeTruthy()
    expect(within(board).queryAllByRole('form').length).toBe(0)
  })

  test('D7, D36: a resident gets no manager panel; M1 gets one per managed community', () => {
    render(<App />)
    chooseUser(R1)
    expect(screen.queryByRole('heading', { name: 'Manager' })).toBe(null)
    expect(screen.getAllByRole('region').map((r) => r.getAttribute('aria-label'))).toEqual([
      'resident in community 1',
    ])
    chooseUser(M1)
    expect(screen.getAllByRole('region').map((r) => r.getAttribute('aria-label'))).toEqual([
      'manager in community 1',
      'manager in community 2',
    ])
    expect(screen.getAllByRole('heading', { name: 'Manager' }).length).toBe(2)
  })
})

describe('the page talks to the API (S-1 D1, D14; backend-design §3, §4)', () => {
  test('S-1 D1: every call the page makes carries the chosen user in X-User-Id', async () => {
    render(<App />)
    chooseUser(R1)
    const resident = region('resident in community 1')
    await submitRequest(resident, 'Plumbing', 'Leak under the sink')
    await within(resident).findByRole('list', { name: 'My requests' })
    expect(api.state.calls.length).toBeGreaterThan(0)
    expect(api.state.calls.map((c) => c.headers.get('X-User-Id'))).toEqual(
      api.state.calls.map(() => String(R1)),
    )
    // backend-design §4: the request list is read from GET /communities/1/requests.
    expect(api.state.calls.some((c) => c.method === 'GET' && c.path === '/communities/1/requests')).toBe(true)
  })

  test('5b: when the server cannot be reached the panel shows "The server could not be reached"', async () => {
    vi.stubGlobal('fetch', () => Promise.reject(new TypeError('Failed to fetch')))
    render(<App />)
    chooseUser(R1)
    const resident = region('resident in community 1')
    // contract-check finding 2 (evidence/final/contract-check.md), human-approved: the schedule panel now shows non-404 errors, so the requests panel and the schedule panel each show one alert.
    await waitFor(() =>
      expect(alerts(resident)).toEqual(['The server could not be reached', 'The server could not be reached']),
    )
    expect(within(resident).getByText('No requests yet.')).toBeTruthy()
  })
})
