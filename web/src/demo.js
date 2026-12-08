// The demo people, communities and units, as scripts/load_demo_data.py creates them in an empty
// schema (ids start at 1). The API has no route that lists users or communities, so the page's
// user selector uses this list. It is a demonstration aid, not authentication (S-1 FA-1, §3).

export const COMMUNITIES = [
  { id: 1, name: 'Mountain Ridge' },
  { id: 2, name: 'Pine Hollow' },
  { id: 3, name: 'Elm Court' },
]

export const UNITS = [
  { id: 1, community: 1, label: '12' },
  { id: 2, community: 1, label: '20' },
  { id: 3, community: 1, label: '14' },
  { id: 4, community: 2, label: '3' },
  { id: 5, community: 3, label: '5' },
]

// Optional account provisioned by scripts/add_demo_admin.py; base USERS stays eight.
export const OPTIONAL_ADMIN = { id: 9, name: 'ADMIN' }

// One entry per membership (S-1 D17): M1 manages two communities.
export const MEMBERSHIPS = [
  { user: 1, name: 'R1', community: 1, role: 'resident', unit: 1 },
  { user: 2, name: 'R2', community: 2, role: 'resident', unit: 4 },
  { user: 3, name: 'R3', community: 1, role: 'resident', unit: 2 },
  { user: 4, name: 'R4', community: 3, role: 'resident', unit: 5 },
  { user: 5, name: 'R5', community: 1, role: 'resident', unit: 3 },
  { user: 6, name: 'M1', community: 1, role: 'manager', unit: null },
  { user: 6, name: 'M1', community: 2, role: 'manager', unit: null },
  { user: 7, name: 'M2', community: 3, role: 'manager', unit: null },
  { user: 8, name: 'B1', community: 1, role: 'board_member', unit: null },
  { user: OPTIONAL_ADMIN.id, name: OPTIONAL_ADMIN.name, community: 1, role: 'admin', unit: null },
  { user: OPTIONAL_ADMIN.id, name: OPTIONAL_ADMIN.name, community: 2, role: 'admin', unit: null },
]

export const USERS = [...new Map(MEMBERSHIPS.filter((m) => m.user !== OPTIONAL_ADMIN.id).map((m) => [m.user, m.name])).entries()].map(
  ([id, name]) => ({ id, name }),
)

// The default REQUEST_CATEGORIES (app/settings.py); the API has no route that lists them.
export const CATEGORIES = ['Plumbing', 'Electrical', 'Landscaping', 'Pool', 'Other']

export const METHODS = ['ach', 'debit', 'credit']

export function membershipsOf(userId) {
  return MEMBERSHIPS.filter((m) => m.user === userId)
}

export function communityName(id) {
  return COMMUNITIES.find((c) => c.id === id)?.name ?? `Community ${id}`
}

export function unitLabel(id) {
  return UNITS.find((u) => u.id === id)?.label ?? String(id)
}
