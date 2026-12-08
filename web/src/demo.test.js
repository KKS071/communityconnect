// The demo people, communities and units the page's user selector uses (S-1 FA-1, D17;
// the data scripts/load_demo_data.py creates in an empty schema).
import { describe, expect, test } from 'vitest'
import { USERS, communityName, membershipsOf, unitLabel } from './demo.js'

describe('demo data (S-1 FA-1)', () => {
  test('FA-1: the selector lists each demo user once', () => {
    expect(USERS).toEqual([
      { id: 1, name: 'R1' },
      { id: 2, name: 'R2' },
      { id: 3, name: 'R3' },
      { id: 4, name: 'R4' },
      { id: 5, name: 'R5' },
      { id: 6, name: 'M1' },
      { id: 7, name: 'M2' },
      { id: 8, name: 'B1' },
    ])
  })

  test('S-1 D17: M1 has one manager membership in each of two communities', () => {
    expect(membershipsOf(6).map((m) => [m.community, m.role])).toEqual([
      [1, 'manager'],
      [2, 'manager'],
    ])
    expect(membershipsOf(99)).toEqual([])
  })

  test('FA-1: community names and unit labels', () => {
    expect(communityName(1)).toBe('Mountain Ridge')
    expect(communityName(2)).toBe('Pine Hollow')
    expect(communityName(3)).toBe('Elm Court')
    expect(unitLabel(1)).toBe('12')
    expect(unitLabel(4)).toBe('3')
  })
})
