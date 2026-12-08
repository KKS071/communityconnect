// Characterization tests for the page's data module, v0 (localStorage, no network).
//
// Handout 5a: these tests pin the CURRENT behaviour of web/src/api/data.js before it is switched
// to fetch (5b). Expected values were taken from reading and running the current module, not from
// docs/backend-design.md. Where the current behaviour looks like a bug or differs from the
// contract (docs/backend-design.md sections 1 to 5), the test still pins it and carries a
// "NOTE (5a)" comment. Do not "fix" those expectations here; they are the 5a bug list.
//
// Demo ids (web/src/demo.js): users R1=1 (resident MR, unit 1), R2=2 (resident PH, unit 4),
// R3=3 (resident MR, unit 2), R4=4 (resident EC, unit 5), R5=5 (resident MR, unit 3),
// M1=6 (manager MR and PH), M2=7 (manager EC), B1=8 (board member MR).
// Communities MR=1, PH=2, EC=3. Units 1, 2, 3 in MR; 4 in PH; 5 in EC.

import { describe, test, expect, beforeEach, afterEach, vi } from 'vitest'
import * as data from '../../web/src/api/data.js'

const R1 = 1
const R2 = 2
const R3 = 3
const R4 = 4
const R5 = 5
const M1 = 6
const M2 = 7
const B1 = 8
const UNKNOWN = 99
const MR = 1
const PH = 2
const EC = 3

const STORE_KEY = 'communityconnect.v0'
const TS = /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$/
const ANY_ID = expect.any(Number)
const ANY_TS = expect.stringMatching(TS)

const NOT_FOUND = { ok: false, status: 404, detail: 'Not found' }
const UNKNOWN_USER = { ok: false, status: 401, detail: 'Unknown user' }
const BAD_BODY = { ok: false, status: 422, detail: 'Invalid request body' }
const NO_RUN = { ok: true, status: 200, data: { charged: 0, failed: 0, skipped: 0 } }

function as(user) {
  data.setCurrentUser(user)
}

function rawStore() {
  return JSON.parse(localStorage.getItem(STORE_KEY))
}

async function submit(user, community, body) {
  as(user)
  const res = await data.submitRequest(community, body)
  expect(res.status).toBe(201)
  return res.data
}

async function schedule(user, community, body) {
  as(user)
  const res = await data.createSchedule(community, body)
  expect(res.status).toBe(201)
  return res.data
}

beforeEach(() => {
  localStorage.clear()
  data.resetStore()
  data.setCurrentUser(null)
})

afterEach(() => {
  vi.useRealTimers()
})

// ---------------------------------------------------------------------------------------------
describe('setCurrentUser / getCurrentUser', () => {
  test('starts as null after setCurrentUser(null)', () => {
    expect(data.getCurrentUser()).toBe(null)
  })

  test('a number is kept as that number', () => {
    expect(data.setCurrentUser(R1)).toBe(undefined)
    expect(data.getCurrentUser()).toBe(1)
  })

  test('a numeric string is converted to a number', () => {
    data.setCurrentUser('6')
    expect(data.getCurrentUser()).toBe(6)
  })

  test('empty string and undefined both mean no user', () => {
    data.setCurrentUser(R1)
    data.setCurrentUser('')
    expect(data.getCurrentUser()).toBe(null)
    data.setCurrentUser(R1)
    data.setCurrentUser(undefined)
    expect(data.getCurrentUser()).toBe(null)
  })

  test('a non-numeric string is stored as NaN, and calls then return 401', async () => {
    data.setCurrentUser('abc')
    expect(data.getCurrentUser()).toBeNaN()
    expect(await data.listRequests(MR)).toStrictEqual(UNKNOWN_USER)
  })

  test('an unknown numeric user is kept, and calls return 401', async () => {
    data.setCurrentUser(UNKNOWN)
    expect(data.getCurrentUser()).toBe(99)
    expect(await data.listRequests(MR)).toStrictEqual(UNKNOWN_USER)
  })

  test('a whitespace-only string becomes user 0 (unknown)', async () => {
    // NOTE (5a): Number(' ') is 0, so a blank header value becomes user 0 instead of "no user".
    // The result is still 401 here, but the value differs from the '' case (null).
    data.setCurrentUser(' ')
    expect(data.getCurrentUser()).toBe(0)
    expect(await data.listRequests(MR)).toStrictEqual(UNKNOWN_USER)
  })

  test('boolean true becomes user 1 (R1)', async () => {
    // NOTE (5a): Number(true) is 1, so setCurrentUser(true) acts as R1. The contract reads the
    // caller from X-User-Id, where a non-integer value is 401 "Unknown user".
    data.setCurrentUser(true)
    expect(data.getCurrentUser()).toBe(1)
    expect(await data.listRequests(MR)).toStrictEqual({ ok: true, status: 200, data: [] })
  })

  test("non-canonical numeric strings such as ' 1 ' and '1e0' become user 1", () => {
    // NOTE (5a): the contract treats X-User-Id as a plain integer; ' 1 ' and '1e0' would not be
    // valid ids there, but v0 accepts them as user 1.
    data.setCurrentUser(' 1 ')
    expect(data.getCurrentUser()).toBe(1)
    data.setCurrentUser('1e0')
    expect(data.getCurrentUser()).toBe(1)
  })

  test('a fractional user id is kept and is unknown (401)', async () => {
    data.setCurrentUser(1.5)
    expect(data.getCurrentUser()).toBe(1.5)
    expect(await data.listRequests(MR)).toStrictEqual(UNKNOWN_USER)
  })

  test('resetStore does not change the current user', () => {
    data.setCurrentUser(M1)
    data.resetStore()
    expect(data.getCurrentUser()).toBe(6)
  })
})

// ---------------------------------------------------------------------------------------------
describe('resetStore', () => {
  test('on an empty store returns undefined synchronously and does not throw', () => {
    // NOTE (5a): resetStore and setCurrentUser are synchronous; every other export is async and
    // resolves to {ok, status, ...}. The 5b switch should keep or document this difference.
    expect(data.resetStore()).toBe(undefined)
    expect(localStorage.getItem(STORE_KEY)).toBe(null)
  })

  test('removes stored requests, schedules and payments', async () => {
    await submit(R1, MR, { category: 'Plumbing', description: 'Leak' })
    await schedule(R1, MR, { method: 'debit', day_of_month: 1, token: 'pm_card_visa' })
    as(M1)
    await data.recordManualPayment(MR, 1, '2026-03')
    expect(localStorage.getItem(STORE_KEY)).not.toBe(null)

    data.resetStore()

    expect(localStorage.getItem(STORE_KEY)).toBe(null)
    as(R1)
    expect(await data.listRequests(MR)).toStrictEqual({ ok: true, status: 200, data: [] })
    expect(await data.getMySchedule(MR)).toStrictEqual(NOT_FOUND)
    as(M1)
    expect(await data.listPayments(MR, '2026-03')).toStrictEqual({ ok: true, status: 200, data: [] })
  })

  test('restarts id generation: the first id after a reset equals the first id before it', async () => {
    const first = await submit(R1, MR, { category: 'Plumbing', description: 'one' })
    await submit(R1, MR, { category: 'Plumbing', description: 'two' })
    data.resetStore()
    const again = await submit(R1, MR, { category: 'Plumbing', description: 'three' })
    expect(again.id).toBe(first.id)
  })

  test('a corrupt store makes every data call reject until resetStore is called', async () => {
    // NOTE (5a): v0 parses localStorage with JSON.parse and does not catch errors, so a corrupt
    // store rejects the promise with a SyntaxError instead of resolving to {ok: false, ...}.
    // The module's own header says every function resolves to {ok, status, ...}.
    localStorage.setItem(STORE_KEY, 'not json')
    as(R1)
    await expect(data.listRequests(MR)).rejects.toThrow(SyntaxError)
    data.resetStore()
    expect(await data.listRequests(MR)).toStrictEqual({ ok: true, status: 200, data: [] })
  })
})

// ---------------------------------------------------------------------------------------------
describe('submitRequest', () => {
  test('a resident creates an Open request for their own unit, description trimmed', async () => {
    as(R1)
    const res = await data.submitRequest(MR, { category: 'Plumbing', description: '  Leak  ' })
    expect(res).toStrictEqual({
      ok: true,
      status: 201,
      data: {
        id: ANY_ID,
        community_id: 1,
        unit_id: 1,
        category: 'Plumbing',
        description: 'Leak',
        status: 'Open',
        created_at: ANY_TS,
      },
    })
  })

  test('submitted_by is not returned', async () => {
    const req = await submit(R5, MR, { category: 'Pool', description: 'Gate' })
    expect(Object.keys(req).sort()).toStrictEqual(
      ['category', 'community_id', 'created_at', 'description', 'id', 'status', 'unit_id'],
    )
    expect(req.unit_id).toBe(3)
  })

  test('ids increase with each new request', async () => {
    const a = await submit(R1, MR, { category: 'Plumbing', description: 'a' })
    const b = await submit(R3, MR, { category: 'Other', description: 'b' })
    expect(b.id).toBeGreaterThan(a.id)
  })

  test('a numeric-string community id is accepted', async () => {
    as(R4)
    const res = await data.submitRequest('3', { category: 'Electrical', description: 'Lights' })
    expect(res).toStrictEqual({
      ok: true,
      status: 201,
      data: {
        id: ANY_ID,
        community_id: 3,
        unit_id: 5,
        category: 'Electrical',
        description: 'Lights',
        status: 'Open',
        created_at: ANY_TS,
      },
    })
  })

  test('every category in the demo list is accepted', async () => {
    for (const category of ['Plumbing', 'Electrical', 'Landscaping', 'Pool', 'Other']) {
      as(R1)
      const res = await data.submitRequest(MR, { category, description: 'x' })
      expect(res.status).toBe(201)
      expect(res.data.category).toBe(category)
    }
  })

  test('no current user -> 401', async () => {
    expect(await data.submitRequest(MR, { category: 'Plumbing', description: 'x' })).toStrictEqual(
      UNKNOWN_USER,
    )
  })

  test('unknown user -> 401, checked before the body', async () => {
    as(UNKNOWN)
    expect(await data.submitRequest(MR, {})).toStrictEqual(UNKNOWN_USER)
  })

  test('manager, board member, and resident of another community -> 404', async () => {
    for (const user of [M1, B1, R2]) {
      as(user)
      expect(
        await data.submitRequest(MR, { category: 'Plumbing', description: 'x' }),
      ).toStrictEqual(NOT_FOUND)
    }
  })

  test('unknown or non-numeric community id -> 404, checked before the body', async () => {
    as(R1)
    expect(await data.submitRequest(UNKNOWN, { category: 'Plumbing', description: 'x' })).toStrictEqual(NOT_FOUND)
    expect(await data.submitRequest('abc', {})).toStrictEqual(NOT_FOUND)
    expect(await data.submitRequest(null, {})).toStrictEqual(NOT_FOUND)
  })

  test("a non-canonical community id such as '01' is accepted as community 1", async () => {
    // NOTE (5a): the contract (section 4) requires path ids to match ^[1-9][0-9]*$, so '01'
    // would be 404 "Not found" there. v0 uses Number('01') === 1.
    as(R1)
    const res = await data.submitRequest('01', { category: 'Plumbing', description: 'x' })
    expect(res.status).toBe(201)
    expect(res.data.community_id).toBe(1)
  })

  test('missing body, missing field, or non-string field -> 422 Invalid request body', async () => {
    as(R1)
    expect(await data.submitRequest(MR)).toStrictEqual(BAD_BODY)
    expect(await data.submitRequest(MR, {})).toStrictEqual(BAD_BODY)
    expect(await data.submitRequest(MR, { category: 'Plumbing' })).toStrictEqual(BAD_BODY)
    expect(await data.submitRequest(MR, { description: 'x' })).toStrictEqual(BAD_BODY)
    expect(await data.submitRequest(MR, { category: 1, description: 'x' })).toStrictEqual(BAD_BODY)
    expect(await data.submitRequest(MR, { category: 'Plumbing', description: 5 })).toStrictEqual(BAD_BODY)
    expect(await data.submitRequest(MR, { category: 'Plumbing', description: null })).toStrictEqual(BAD_BODY)
  })

  test('a null body rejects with a TypeError', async () => {
    // NOTE (5a): the "= {}" default covers only undefined, so null is destructured and throws.
    // The contract answers a non-object body with 422 "Invalid request body".
    as(R1)
    await expect(data.submitRequest(MR, null)).rejects.toThrow(TypeError)
  })

  test('blank description -> 422 Description is required', async () => {
    as(R1)
    for (const description of ['', '   ', '\n\t']) {
      expect(await data.submitRequest(MR, { category: 'Plumbing', description })).toStrictEqual({
        ok: false,
        status: 422,
        detail: 'Description is required',
      })
    }
  })

  test('2000 characters after trimming is accepted; 2001 -> 422 Description is too long', async () => {
    as(R1)
    const ok = await data.submitRequest(MR, { category: 'Plumbing', description: ` ${'a'.repeat(2000)} ` })
    expect(ok.status).toBe(201)
    expect(ok.data.description).toBe('a'.repeat(2000))
    expect(await data.submitRequest(MR, { category: 'Plumbing', description: 'a'.repeat(2001) })).toStrictEqual({
      ok: false,
      status: 422,
      detail: 'Description is too long',
    })
  })

  test('length is counted in UTF-16 code units: 1001 emoji -> Description is too long', async () => {
    // NOTE (5a): v0 uses String.length (UTF-16 code units). 1001 emoji are 1001 characters
    // (code points) and fit MAX_DESCRIPTION_CHARS=2000 under the contract (Python len and
    // PostgreSQL char_length count code points), but v0 counts 2002 and refuses them.
    as(R1)
    expect(await data.submitRequest(MR, { category: 'Plumbing', description: '\u{1F600}'.repeat(1001) })).toStrictEqual({
      ok: false,
      status: 422,
      detail: 'Description is too long',
    })
  })

  test('unknown or wrongly cased category -> 422 Unknown category', async () => {
    as(R1)
    for (const category of ['plumbing', 'Roof', '']) {
      expect(await data.submitRequest(MR, { category, description: 'x' })).toStrictEqual({
        ok: false,
        status: 422,
        detail: 'Unknown category',
      })
    }
  })

  test('unknown category and blank description -> Description is required (description first)', async () => {
    // NOTE (5a): the contract (section 5) checks value rules "in field order", and the body
    // field order is category, description, so the contract would report "Unknown category"
    // first. v0 checks the description before the category.
    as(R1)
    expect(await data.submitRequest(MR, { category: 'Roof', description: '  ' })).toStrictEqual({
      ok: false,
      status: 422,
      detail: 'Description is required',
    })
  })

  test('a rejected submission stores nothing', async () => {
    as(R1)
    await data.submitRequest(MR, { category: 'Roof', description: 'x' })
    await data.submitRequest(MR, { category: 'Plumbing', description: ' ' })
    expect(await data.listRequests(MR)).toStrictEqual({ ok: true, status: 200, data: [] })
  })
})

// ---------------------------------------------------------------------------------------------
describe('listRequests', () => {
  test('empty data -> 200 []', async () => {
    as(R1)
    expect(await data.listRequests(MR)).toStrictEqual({ ok: true, status: 200, data: [] })
  })

  test('returns only the caller own requests, newest first', async () => {
    const a = await submit(R1, MR, { category: 'Plumbing', description: 'first' })
    await submit(R3, MR, { category: 'Pool', description: 'neighbor' })
    const b = await submit(R1, MR, { category: 'Other', description: 'second' })
    const c = await submit(R1, MR, { category: 'Electrical', description: 'third' })
    as(R1)
    expect(await data.listRequests(MR)).toStrictEqual({ ok: true, status: 200, data: [c, b, a] })
  })

  test('a numeric-string community id is accepted', async () => {
    const a = await submit(R1, MR, { category: 'Plumbing', description: 'x' })
    as(R1)
    expect(await data.listRequests('1')).toStrictEqual({ ok: true, status: 200, data: [a] })
  })

  test('no user or unknown user -> 401', async () => {
    expect(await data.listRequests(MR)).toStrictEqual(UNKNOWN_USER)
    as(UNKNOWN)
    expect(await data.listRequests(MR)).toStrictEqual(UNKNOWN_USER)
  })

  test('manager, board member, or resident of another community -> 404', async () => {
    await submit(R1, MR, { category: 'Plumbing', description: 'x' })
    for (const user of [M1, B1, R2]) {
      as(user)
      expect(await data.listRequests(MR)).toStrictEqual(NOT_FOUND)
    }
  })

  test('unknown or non-numeric community -> 404', async () => {
    as(R1)
    expect(await data.listRequests(UNKNOWN)).toStrictEqual(NOT_FOUND)
    expect(await data.listRequests('abc')).toStrictEqual(NOT_FOUND)
    expect(await data.listRequests(undefined)).toStrictEqual(NOT_FOUND)
  })
})

// ---------------------------------------------------------------------------------------------
describe('getRequest', () => {
  test('the submitter reads their request', async () => {
    const a = await submit(R1, MR, { category: 'Plumbing', description: 'Leak' })
    as(R1)
    expect(await data.getRequest(a.id)).toStrictEqual({ ok: true, status: 200, data: a })
  })

  test('a numeric-string id is accepted', async () => {
    const a = await submit(R1, MR, { category: 'Plumbing', description: 'Leak' })
    as(R1)
    expect(await data.getRequest(String(a.id))).toStrictEqual({ ok: true, status: 200, data: a })
  })

  test("a non-canonical id such as '01' is accepted", async () => {
    // NOTE (5a): the contract (section 4) answers a path id that does not match ^[1-9][0-9]*$
    // with 404 "Not found"; v0 converts '01' to 1.
    const a = await submit(R1, MR, { category: 'Plumbing', description: 'Leak' })
    expect(a.id).toBe(1) // first id after reset in this test
    as(R1)
    expect(await data.getRequest('01')).toStrictEqual({ ok: true, status: 200, data: a })
  })

  test('empty data -> 404', async () => {
    as(R1)
    expect(await data.getRequest(1)).toStrictEqual(NOT_FOUND)
  })

  test("a neighbor's request, or a manager or board member reading it -> 404", async () => {
    const a = await submit(R1, MR, { category: 'Plumbing', description: 'Leak' })
    for (const user of [R3, M1, B1, R2]) {
      as(user)
      expect(await data.getRequest(a.id)).toStrictEqual(NOT_FOUND)
    }
  })

  test('missing, non-numeric, zero or negative id -> 404', async () => {
    await submit(R1, MR, { category: 'Plumbing', description: 'Leak' })
    as(R1)
    for (const id of [999, 'abc', 0, -1, null, undefined]) {
      expect(await data.getRequest(id)).toStrictEqual(NOT_FOUND)
    }
  })

  test('no user or unknown user -> 401 even for a missing id', async () => {
    expect(await data.getRequest(999)).toStrictEqual(UNKNOWN_USER)
    as(UNKNOWN)
    expect(await data.getRequest(999)).toStrictEqual(UNKNOWN_USER)
  })
})

// ---------------------------------------------------------------------------------------------
describe('createSchedule', () => {
  test('a resident creates an active schedule for their unit; token is not returned', async () => {
    as(R1)
    const res = await data.createSchedule(MR, { method: 'debit', day_of_month: 15, token: 'pm_card_visa' })
    expect(res).toStrictEqual({
      ok: true,
      status: 201,
      data: { id: ANY_ID, unit_id: 1, method: 'debit', day_of_month: 15, active: true },
    })
    expect('token' in res.data).toBe(false)
    expect(JSON.stringify(res)).not.toContain('pm_card_visa')
  })

  test('the schedule has no created_at field', async () => {
    // NOTE (5a): the data model (section 1) gives schedules a created_at column. ScheduleOut
    // does not expose it, so this matches the response contract, but v0 does not store one.
    await schedule(R1, MR, { method: 'credit', day_of_month: 1, token: 't' })
    expect(rawStore().schedules[0]).toStrictEqual({
      id: ANY_ID,
      unit_id: 1,
      method: 'credit',
      day_of_month: 1,
      token: 't',
      active: true,
    })
  })

  test('requests, schedules and payments share one id counter', async () => {
    // NOTE (5a): v0 uses one nextId for every record kind. In the contract each table has its
    // own identity column, so ids are independent per table.
    const req = await submit(R1, MR, { category: 'Plumbing', description: 'x' })
    const sch = await schedule(R1, MR, { method: 'debit', day_of_month: 1, token: 't' })
    expect(sch.id).toBe(req.id + 1)
  })

  test('all three methods and days 1 and 28 are accepted', async () => {
    as(R1)
    expect((await data.createSchedule(MR, { method: 'ach', day_of_month: 1, token: 't' })).status).toBe(201)
    as(R3)
    expect((await data.createSchedule(MR, { method: 'credit', day_of_month: 28, token: 't' })).status).toBe(201)
    as(R5)
    const res = await data.createSchedule('1', { method: 'debit', day_of_month: 10, token: 't' })
    expect(res).toStrictEqual({
      ok: true,
      status: 201,
      data: { id: ANY_ID, unit_id: 3, method: 'debit', day_of_month: 10, active: true },
    })
  })

  test('the token is stored as given, not trimmed', async () => {
    await schedule(R1, MR, { method: 'debit', day_of_month: 1, token: '  tok  ' })
    expect(rawStore().schedules[0].token).toBe('  tok  ')
  })

  test('no user or unknown user -> 401', async () => {
    const body = { method: 'debit', day_of_month: 1, token: 't' }
    expect(await data.createSchedule(MR, body)).toStrictEqual(UNKNOWN_USER)
    as(UNKNOWN)
    expect(await data.createSchedule(MR, body)).toStrictEqual(UNKNOWN_USER)
  })

  test('manager, board member, resident of another community, unknown community -> 404', async () => {
    const body = { method: 'debit', day_of_month: 1, token: 't' }
    for (const user of [M1, B1, R2]) {
      as(user)
      expect(await data.createSchedule(MR, body)).toStrictEqual(NOT_FOUND)
    }
    as(R1)
    expect(await data.createSchedule(UNKNOWN, body)).toStrictEqual(NOT_FOUND)
    expect(await data.createSchedule('abc', {})).toStrictEqual(NOT_FOUND)
  })

  test('missing body, missing field or wrong type -> 422 Invalid request body', async () => {
    as(R1)
    for (const body of [
      undefined,
      {},
      { day_of_month: 1, token: 't' },
      { method: 'debit', token: 't' },
      { method: 'debit', day_of_month: 1 },
      { method: 1, day_of_month: 1, token: 't' },
      { method: 'debit', day_of_month: '15', token: 't' },
      { method: 'debit', day_of_month: 1.5, token: 't' },
      { method: 'debit', day_of_month: null, token: 't' },
      { method: 'debit', day_of_month: 1, token: 123 },
    ]) {
      expect(await data.createSchedule(MR, body)).toStrictEqual(BAD_BODY)
    }
  })

  test('a null body rejects with a TypeError', async () => {
    // NOTE (5a): as in submitRequest, null bypasses the "= {}" default and throws; the contract
    // answers a non-object body with 422 "Invalid request body".
    as(R1)
    await expect(data.createSchedule(MR, null)).rejects.toThrow(TypeError)
  })

  test('day 15.0 is accepted as an integer', async () => {
    as(R1)
    const res = await data.createSchedule(MR, { method: 'debit', day_of_month: 15.0, token: 't' })
    expect(res.status).toBe(201)
    expect(res.data.day_of_month).toBe(15)
  })

  test('unknown or wrongly cased method -> 422 Unknown method', async () => {
    as(R1)
    for (const method of ['DEBIT', 'manual', 'card', '']) {
      expect(await data.createSchedule(MR, { method, day_of_month: 1, token: 't' })).toStrictEqual({
        ok: false,
        status: 422,
        detail: 'Unknown method',
      })
    }
  })

  test('day outside 1 to 28 -> 422 Day must be 1 to 28', async () => {
    as(R1)
    for (const day_of_month of [0, 29, 31, -1]) {
      expect(await data.createSchedule(MR, { method: 'debit', day_of_month, token: 't' })).toStrictEqual({
        ok: false,
        status: 422,
        detail: 'Day must be 1 to 28',
      })
    }
  })

  test('blank token -> 422 Token is required', async () => {
    as(R1)
    for (const token of ['', '   ']) {
      expect(await data.createSchedule(MR, { method: 'debit', day_of_month: 1, token })).toStrictEqual({
        ok: false,
        status: 422,
        detail: 'Token is required',
      })
    }
  })

  test('value rules are checked in field order: method, then day, then token', async () => {
    as(R1)
    expect(await data.createSchedule(MR, { method: 'x', day_of_month: 99, token: '' })).toStrictEqual({
      ok: false,
      status: 422,
      detail: 'Unknown method',
    })
    expect(await data.createSchedule(MR, { method: 'ach', day_of_month: 99, token: '' })).toStrictEqual({
      ok: false,
      status: 422,
      detail: 'Day must be 1 to 28',
    })
  })

  test('a second schedule for the same unit -> 409 Schedule already exists; values checked first', async () => {
    await schedule(R1, MR, { method: 'debit', day_of_month: 1, token: 't' })
    as(R1)
    expect(await data.createSchedule(MR, { method: 'credit', day_of_month: 2, token: 'u' })).toStrictEqual({
      ok: false,
      status: 409,
      detail: 'Schedule already exists',
    })
    expect(await data.createSchedule(MR, { method: 'bogus', day_of_month: 2, token: 'u' })).toStrictEqual({
      ok: false,
      status: 422,
      detail: 'Unknown method',
    })
  })

  test('a rejected create stores nothing', async () => {
    as(R1)
    await data.createSchedule(MR, { method: 'debit', day_of_month: 29, token: 't' })
    expect(await data.getMySchedule(MR)).toStrictEqual(NOT_FOUND)
  })
})

// ---------------------------------------------------------------------------------------------
describe('getMySchedule', () => {
  test('returns the caller schedule without the token', async () => {
    const created = await schedule(R1, MR, { method: 'credit', day_of_month: 5, token: 'secret-tok' })
    as(R1)
    const res = await data.getMySchedule(MR)
    expect(res).toStrictEqual({
      ok: true,
      status: 200,
      data: { id: created.id, unit_id: 1, method: 'credit', day_of_month: 5, active: true },
    })
    expect('token' in res.data).toBe(false)
    expect(JSON.stringify(res)).not.toContain('secret-tok')
  })

  test('empty data -> 404 Not found (same body as a hidden record)', async () => {
    as(R1)
    expect(await data.getMySchedule(MR)).toStrictEqual(NOT_FOUND)
  })

  test("a neighbor's schedule is not returned", async () => {
    await schedule(R1, MR, { method: 'debit', day_of_month: 1, token: 't' })
    as(R3)
    expect(await data.getMySchedule(MR)).toStrictEqual(NOT_FOUND)
  })

  test('manager, board member, resident of another community, unknown community -> 404', async () => {
    await schedule(R1, MR, { method: 'debit', day_of_month: 1, token: 't' })
    for (const user of [M1, B1, R2]) {
      as(user)
      expect(await data.getMySchedule(MR)).toStrictEqual(NOT_FOUND)
    }
    as(R1)
    expect(await data.getMySchedule(PH)).toStrictEqual(NOT_FOUND)
    expect(await data.getMySchedule('abc')).toStrictEqual(NOT_FOUND)
  })

  test('no user or unknown user -> 401', async () => {
    expect(await data.getMySchedule(MR)).toStrictEqual(UNKNOWN_USER)
    as(UNKNOWN)
    expect(await data.getMySchedule(MR)).toStrictEqual(UNKNOWN_USER)
  })
})

// ---------------------------------------------------------------------------------------------
describe('listPayments', () => {
  test('empty data -> 200 [] for a manager and for a resident', async () => {
    as(M1)
    expect(await data.listPayments(MR, '2026-03')).toStrictEqual({ ok: true, status: 200, data: [] })
    as(R1)
    expect(await data.listPayments(MR, '2026-03')).toStrictEqual({ ok: true, status: 200, data: [] })
  })

  test('a manager sees every unit of the community for that month, ordered by unit', async () => {
    as(M1)
    const p3 = (await data.recordManualPayment(MR, 3, '2026-03')).data
    const p1 = (await data.recordManualPayment(MR, 1, '2026-03')).data
    await data.recordManualPayment(MR, 2, '2026-04')
    expect(await data.listPayments(MR, '2026-03')).toStrictEqual({ ok: true, status: 200, data: [p1, p3] })
  })

  test("a resident sees only their own unit's payments", async () => {
    as(M1)
    const p1 = (await data.recordManualPayment(MR, 1, '2026-03')).data
    await data.recordManualPayment(MR, 2, '2026-03')
    as(R1)
    expect(await data.listPayments(MR, '2026-03')).toStrictEqual({ ok: true, status: 200, data: [p1] })
    as(R5)
    expect(await data.listPayments('1', '2026-03')).toStrictEqual({ ok: true, status: 200, data: [] })
  })

  test('a manager of another community, a board member, and a resident elsewhere -> 404', async () => {
    as(M1)
    await data.recordManualPayment(MR, 1, '2026-03')
    for (const user of [M2, B1, R2, R4]) {
      as(user)
      expect(await data.listPayments(MR, '2026-03')).toStrictEqual(NOT_FOUND)
    }
  })

  test('M1 also manages PH and sees its (empty) list', async () => {
    as(M1)
    expect(await data.listPayments(PH, '2026-03')).toStrictEqual({ ok: true, status: 200, data: [] })
  })

  test('unknown community -> 404, and 404 is returned before the month is checked', async () => {
    as(M1)
    expect(await data.listPayments(UNKNOWN, '2026-03')).toStrictEqual(NOT_FOUND)
    as(B1)
    expect(await data.listPayments(MR, 'bad')).toStrictEqual(NOT_FOUND)
  })

  test('no user or unknown user -> 401', async () => {
    expect(await data.listPayments(MR, '2026-03')).toStrictEqual(UNKNOWN_USER)
    as(UNKNOWN)
    expect(await data.listPayments(MR, '2026-03')).toStrictEqual(UNKNOWN_USER)
  })

  test('missing or malformed month -> 422 Invalid month', async () => {
    as(M1)
    for (const month of [undefined, null, 202603, '', '2026-3', '2026-00', '2026-13', '2026-03-01', '26-03']) {
      expect(await data.listPayments(MR, month)).toStrictEqual({ ok: false, status: 422, detail: 'Invalid month' })
    }
  })
})

// ---------------------------------------------------------------------------------------------
describe('runPayments', () => {
  test('empty data -> 200 with all counts 0', async () => {
    as(M1)
    expect(await data.runPayments('2026-03-01')).toStrictEqual(NO_RUN)
  })

  test('charges card schedules due by today; declined token -> Failed; ach is skipped silently', async () => {
    // NOTE (5a): ach schedules are not charged (S-6 OQ2) and are not counted in any of
    // charged / failed / skipped.
    // NOTE (5a): v0 writes the final status (Paid or Failed) at once; the contract's Pending
    // state (data model, INV-12, OQ5) does not exist in v0.
    await schedule(R1, MR, { method: 'debit', day_of_month: 1, token: 'pm_card_visa' })
    await schedule(R3, MR, { method: 'credit', day_of_month: 1, token: 'pm_card_chargeDeclined' })
    await schedule(R5, MR, { method: 'ach', day_of_month: 1, token: 'ach_tok' })
    as(M1)
    expect(await data.runPayments('2026-03-01')).toStrictEqual({
      ok: true,
      status: 200,
      data: { charged: 1, failed: 1, skipped: 0 },
    })
    const list = await data.listPayments(MR, '2026-03')
    expect(list).toStrictEqual({
      ok: true,
      status: 200,
      data: [
        {
          id: ANY_ID,
          unit_id: 1,
          billing_month: '2026-03',
          amount_cents: 18500,
          method: 'debit',
          status: 'Paid',
          attempt: 1,
          created_at: ANY_TS,
        },
        {
          id: ANY_ID,
          unit_id: 2,
          billing_month: '2026-03',
          amount_cents: 18500,
          method: 'credit',
          status: 'Failed',
          attempt: 1,
          created_at: ANY_TS,
        },
      ],
    })
    expect(list.data[1].id).toBeGreaterThan(list.data[0].id)
  })

  test('payments carry no failed_on, processor_id or idempotency_key', async () => {
    // NOTE (5a): the data model (section 1) has failed_on, processor_id and idempotency_key on
    // payments; v0 stores none of them. PaymentOut does not expose them, so the response shape
    // matches, but nothing in v0 enforces idempotency (INV-10).
    await schedule(R3, MR, { method: 'credit', day_of_month: 1, token: 'pm_card_chargeDeclined' })
    as(M1)
    await data.runPayments('2026-03-02')
    expect(Object.keys(rawStore().payments[0]).sort()).toStrictEqual(
      ['amount_cents', 'attempt', 'billing_month', 'created_at', 'id', 'method', 'status', 'unit_id'],
    )
  })

  test('a second run counts the Paid unit as skipped and does not retry the Failed one', async () => {
    // NOTE (5a): no retry after RETRY_DELAY_DAYS and no MAX_PAYMENT_ATTEMPTS: a Failed month is
    // never charged again by a run, and it is not counted in any total (AC-22 behaviour missing).
    await schedule(R1, MR, { method: 'debit', day_of_month: 1, token: 'pm_card_visa' })
    await schedule(R3, MR, { method: 'credit', day_of_month: 1, token: 'pm_card_chargeDeclined' })
    as(M1)
    await data.runPayments('2026-03-01')
    expect(await data.runPayments('2026-03-01')).toStrictEqual({
      ok: true,
      status: 200,
      data: { charged: 0, failed: 0, skipped: 1 },
    })
    expect(await data.runPayments('2026-03-28')).toStrictEqual({
      ok: true,
      status: 200,
      data: { charged: 0, failed: 0, skipped: 1 },
    })
    const rows = (await data.listPayments(MR, '2026-03')).data
    expect(rows.map((p) => [p.unit_id, p.status, p.attempt])).toStrictEqual([
      [1, 'Paid', 1],
      [2, 'Failed', 1],
    ])
  })

  test('a schedule whose day has not come yet is not charged and not counted', async () => {
    await schedule(R1, MR, { method: 'debit', day_of_month: 15, token: 'pm_card_visa' })
    as(M1)
    expect(await data.runPayments('2026-03-14')).toStrictEqual(NO_RUN)
    expect(await data.listPayments(MR, '2026-03')).toStrictEqual({ ok: true, status: 200, data: [] })
    expect(await data.runPayments('2026-03-15')).toStrictEqual({
      ok: true,
      status: 200,
      data: { charged: 1, failed: 0, skipped: 0 },
    })
  })

  test('a new month is charged again', async () => {
    await schedule(R1, MR, { method: 'debit', day_of_month: 1, token: 'pm_card_visa' })
    as(M1)
    await data.runPayments('2026-03-01')
    expect(await data.runPayments('2026-04-01')).toStrictEqual({
      ok: true,
      status: 200,
      data: { charged: 1, failed: 0, skipped: 0 },
    })
  })

  test('only the current month is charged; an earlier unpaid month is not caught up', async () => {
    await schedule(R1, MR, { method: 'debit', day_of_month: 1, token: 'pm_card_visa' })
    as(M1)
    await data.runPayments('2026-05-01')
    expect(await data.listPayments(MR, '2026-04')).toStrictEqual({ ok: true, status: 200, data: [] })
  })

  test('schedules in communities with no dues (PH, EC) are not charged and not counted', async () => {
    // NOTE (5a): dues live in a hard-coded table in data.js (DUES = {1: 18500}) rather than
    // coming from the community; a run silently ignores schedules where dues are not set.
    await schedule(R2, PH, { method: 'debit', day_of_month: 1, token: 'pm_card_visa' })
    await schedule(R4, EC, { method: 'credit', day_of_month: 1, token: 'pm_card_visa' })
    as(M1)
    expect(await data.runPayments('2026-03-01')).toStrictEqual(NO_RUN)
    expect(await data.listPayments(PH, '2026-03')).toStrictEqual({ ok: true, status: 200, data: [] })
  })

  test('a manager of any community runs payments for every community (M2 charges MR)', async () => {
    // NOTE (5a): a run is global: M2 manages only EC but the run charges MR schedules. This
    // matches the contract's 404 rule ("not a manager in any community"), but the scope is
    // worth confirming against S-6 D32/D36.
    await schedule(R1, MR, { method: 'debit', day_of_month: 1, token: 'pm_card_visa' })
    as(M2)
    expect(await data.runPayments('2026-03-01')).toStrictEqual({
      ok: true,
      status: 200,
      data: { charged: 1, failed: 0, skipped: 0 },
    })
  })

  test('a manual payment for the month makes the run count the unit as skipped', async () => {
    await schedule(R1, MR, { method: 'debit', day_of_month: 1, token: 'pm_card_visa' })
    as(M1)
    await data.recordManualPayment(MR, 1, '2026-03')
    expect(await data.runPayments('2026-03-01')).toStrictEqual({
      ok: true,
      status: 200,
      data: { charged: 0, failed: 0, skipped: 1 },
    })
  })

  test('no user or unknown user -> 401', async () => {
    expect(await data.runPayments('2026-03-01')).toStrictEqual(UNKNOWN_USER)
    as(UNKNOWN)
    expect(await data.runPayments('2026-03-01')).toStrictEqual(UNKNOWN_USER)
  })

  test('residents and board members -> 404, checked before the date', async () => {
    for (const user of [R1, R2, B1]) {
      as(user)
      expect(await data.runPayments('2026-03-01')).toStrictEqual(NOT_FOUND)
      expect(await data.runPayments('not a date')).toStrictEqual(NOT_FOUND)
    }
  })

  test('malformed or non-string today -> 422 Invalid date', async () => {
    as(M1)
    for (const today of [
      '',
      'today',
      '2026-3-1',
      '2026/03/01',
      '20260301',
      '2026-03-01T00:00:00Z',
      ' 2026-03-01',
      null,
      20260301,
      new Date('2026-03-01'),
    ]) {
      expect(await data.runPayments(today)).toStrictEqual({ ok: false, status: 422, detail: 'Invalid date' })
    }
  })

  test('an impossible calendar date such as 2026-02-30 is accepted', async () => {
    // NOTE (5a): v0 checks today only against /^\d{4}-\d{2}-\d{2}$/, so 2026-02-30 is not
    // "Invalid date"; the run uses day 30 of February.
    await schedule(R1, MR, { method: 'debit', day_of_month: 28, token: 'pm_card_visa' })
    as(M1)
    expect(await data.runPayments('2026-02-30')).toStrictEqual({
      ok: true,
      status: 200,
      data: { charged: 1, failed: 0, skipped: 0 },
    })
    expect((await data.listPayments(MR, '2026-02')).data[0].billing_month).toBe('2026-02')
  })

  test('month 13 is accepted and creates a payment with an invalid billing_month', async () => {
    // NOTE (5a): '2026-13-15' passes the date check, and the run stores billing_month '2026-13',
    // which breaks INV-14 (billing_month is YYYY-MM with month 01 to 12). listPayments cannot
    // show it because it rejects '2026-13' as "Invalid month".
    await schedule(R1, MR, { method: 'debit', day_of_month: 1, token: 'pm_card_visa' })
    as(M1)
    expect(await data.runPayments('2026-13-15')).toStrictEqual({
      ok: true,
      status: 200,
      data: { charged: 1, failed: 0, skipped: 0 },
    })
    expect(rawStore().payments.map((p) => p.billing_month)).toStrictEqual(['2026-13'])
    expect(await data.listPayments(MR, '2026-13')).toStrictEqual({ ok: false, status: 422, detail: 'Invalid month' })
  })

  test('day 00 is accepted and charges nothing', async () => {
    // NOTE (5a): '2026-03-00' is accepted as a date; day 0 is before every schedule day.
    await schedule(R1, MR, { method: 'debit', day_of_month: 1, token: 'pm_card_visa' })
    as(M1)
    expect(await data.runPayments('2026-03-00')).toStrictEqual(NO_RUN)
  })

  test('without today, the run uses the real clock (UTC date)', async () => {
    // NOTE (5a): with no today, v0 uses the browser clock's UTC date (toISOString). The run is
    // not repeatable in tests without faking the clock.
    vi.useFakeTimers({ toFake: ['Date'] })
    vi.setSystemTime(new Date('2026-03-15T12:00:00Z'))
    await schedule(R1, MR, { method: 'debit', day_of_month: 15, token: 'pm_card_visa' })
    await schedule(R3, MR, { method: 'debit', day_of_month: 16, token: 'pm_card_visa' })
    as(M1)
    expect(await data.runPayments()).toStrictEqual({
      ok: true,
      status: 200,
      data: { charged: 1, failed: 0, skipped: 0 },
    })
    expect(await data.runPayments(undefined)).toStrictEqual({
      ok: true,
      status: 200,
      data: { charged: 0, failed: 0, skipped: 1 },
    })
    const rows = (await data.listPayments(MR, '2026-03')).data
    expect(rows.map((p) => [p.unit_id, p.billing_month, p.status])).toStrictEqual([[1, '2026-03', 'Paid']])
    expect(rows[0].created_at).toBe('2026-03-15T12:00:00Z')
  })

  test('without today, the month comes from the UTC date, not the local date', async () => {
    // NOTE (5a): at 23:30 on 31 March in UTC-5 the UTC date is already 1 April, so the run bills
    // April. A resident's local day may differ from the billing day used.
    vi.useFakeTimers({ toFake: ['Date'] })
    vi.setSystemTime(new Date('2026-04-01T04:30:00Z'))
    await schedule(R1, MR, { method: 'debit', day_of_month: 1, token: 'pm_card_visa' })
    as(M1)
    await data.runPayments()
    expect(rawStore().payments.map((p) => p.billing_month)).toStrictEqual(['2026-04'])
  })
})

// ---------------------------------------------------------------------------------------------
describe('recordManualPayment', () => {
  test('a manager records a Paid manual payment at the community dues', async () => {
    as(M1)
    expect(await data.recordManualPayment(MR, 1, '2026-03')).toStrictEqual({
      ok: true,
      status: 201,
      data: {
        id: ANY_ID,
        unit_id: 1,
        billing_month: '2026-03',
        amount_cents: 18500,
        method: 'manual',
        status: 'Paid',
        attempt: 1,
        created_at: ANY_TS,
      },
    })
  })

  test('numeric-string ids are accepted', async () => {
    as(M1)
    const res = await data.recordManualPayment('1', '3', '2026-12')
    expect(res.status).toBe(201)
    expect(res.data.unit_id).toBe(3)
    expect(res.data.billing_month).toBe('2026-12')
  })

  test('the payment shows in the list', async () => {
    as(M1)
    const p = (await data.recordManualPayment(MR, 2, '2026-03')).data
    expect(await data.listPayments(MR, '2026-03')).toStrictEqual({ ok: true, status: 200, data: [p] })
  })

  test('a second payment for the same unit and month -> 409 Payment already recorded', async () => {
    as(M1)
    await data.recordManualPayment(MR, 1, '2026-03')
    expect(await data.recordManualPayment(MR, 1, '2026-03')).toStrictEqual({
      ok: false,
      status: 409,
      detail: 'Payment already recorded',
    })
    expect((await data.recordManualPayment(MR, 1, '2026-04')).status).toBe(201)
  })

  test('a month already Paid by a run -> 409 Payment already recorded', async () => {
    await schedule(R1, MR, { method: 'debit', day_of_month: 1, token: 'pm_card_visa' })
    as(M1)
    await data.runPayments('2026-03-01')
    expect(await data.recordManualPayment(MR, 1, '2026-03')).toStrictEqual({
      ok: false,
      status: 409,
      detail: 'Payment already recorded',
    })
  })

  test('after a Failed scheduled payment, a manual payment is allowed and also has attempt 1', async () => {
    // NOTE (5a): v0 sets attempt 1 on every manual payment, even when attempt 1 already exists
    // for the month (the Failed scheduled charge). The contract keys manual payments as
    // {unit}:{month}:manual; the attempt value for a manual payment should be confirmed.
    // NOTE (5a): v0 never returns 409 "Scheduled payment is pending" (OQ5), because it has no
    // Pending state.
    await schedule(R3, MR, { method: 'credit', day_of_month: 1, token: 'pm_card_chargeDeclined' })
    as(M1)
    await data.runPayments('2026-03-01')
    const manual = await data.recordManualPayment(MR, 2, '2026-03')
    expect(manual).toStrictEqual({
      ok: true,
      status: 201,
      data: {
        id: ANY_ID,
        unit_id: 2,
        billing_month: '2026-03',
        amount_cents: 18500,
        method: 'manual',
        status: 'Paid',
        attempt: 1,
        created_at: ANY_TS,
      },
    })
    const rows = (await data.listPayments(MR, '2026-03')).data
    expect(rows.map((p) => [p.unit_id, p.method, p.status, p.attempt])).toStrictEqual([
      [2, 'credit', 'Failed', 1],
      [2, 'manual', 'Paid', 1],
    ])
  })

  test('a community with no dues (PH) -> 409 Dues are not set', async () => {
    as(M1)
    expect(await data.recordManualPayment(PH, 4, '2026-03')).toStrictEqual({
      ok: false,
      status: 409,
      detail: 'Dues are not set',
    })
    expect(await data.listPayments(PH, '2026-03')).toStrictEqual({ ok: true, status: 200, data: [] })
  })

  test('EC (no dues) -> 409 Dues are not set for its manager M2', async () => {
    as(M2)
    expect(await data.recordManualPayment(EC, 5, '2026-03')).toStrictEqual({
      ok: false,
      status: 409,
      detail: 'Dues are not set',
    })
  })

  test('no user or unknown user -> 401', async () => {
    expect(await data.recordManualPayment(MR, 1, '2026-03')).toStrictEqual(UNKNOWN_USER)
    as(UNKNOWN)
    expect(await data.recordManualPayment(MR, 1, '2026-03')).toStrictEqual(UNKNOWN_USER)
  })

  test('residents, board members and a manager of another community -> 404', async () => {
    for (const user of [R1, B1, M2]) {
      as(user)
      expect(await data.recordManualPayment(MR, 1, '2026-03')).toStrictEqual(NOT_FOUND)
    }
  })

  test('unit not in the community, unknown unit, unknown community -> 404, before the body', async () => {
    as(M1)
    expect(await data.recordManualPayment(MR, 4, '2026-03')).toStrictEqual(NOT_FOUND)
    expect(await data.recordManualPayment(MR, 99, '2026-03')).toStrictEqual(NOT_FOUND)
    expect(await data.recordManualPayment(MR, 'abc', 123)).toStrictEqual(NOT_FOUND)
    expect(await data.recordManualPayment(UNKNOWN, 1, '2026-03')).toStrictEqual(NOT_FOUND)
  })

  test('missing or non-string billing month -> 422 Invalid request body', async () => {
    as(M1)
    for (const month of [undefined, null, 202603, { billing_month: '2026-03' }]) {
      expect(await data.recordManualPayment(MR, 1, month)).toStrictEqual(BAD_BODY)
    }
  })

  test('malformed billing month -> 422 Invalid billing month, before the 409 dues check', async () => {
    as(M1)
    for (const month of ['', '2026-3', '2026-00', '2026-13', '2026-03-01', 'March']) {
      expect(await data.recordManualPayment(MR, 1, month)).toStrictEqual({
        ok: false,
        status: 422,
        detail: 'Invalid billing month',
      })
    }
    expect(await data.recordManualPayment(PH, 4, '2026-13')).toStrictEqual({
      ok: false,
      status: 422,
      detail: 'Invalid billing month',
    })
  })

  test('a rejected manual payment stores nothing', async () => {
    as(M1)
    await data.recordManualPayment(MR, 1, '2026-13')
    await data.recordManualPayment(PH, 4, '2026-03')
    expect(localStorage.getItem(STORE_KEY)).toBe(null)
  })
})
