// The CommunityConnect page (S-1 FA-1, S-6 FA-1/FA-2; ADR 0005). Every call goes through
// ./api/data.js. The user selector stands in for sign-in; it is not authentication (S-1 §3).
// Styling: the design system in ./styles/ (docs/design-system.md).
import { useState } from 'react'
import * as data from './api/data.js'
import { USERS, OPTIONAL_ADMIN, communityName, membershipsOf, unitLabel } from './demo.js'
import RequestsPanel from './panels/RequestsPanel.jsx'
import SchedulePanel from './panels/SchedulePanel.jsx'
import PaymentsPanel from './panels/PaymentsPanel.jsx'
import ManagerPanel from './panels/ManagerPanel.jsx'
import ManagerRequestsPanel from './panels/ManagerRequestsPanel.jsx'
import EstatePanel from './panels/EstatePanel.jsx'

const ROLE_NAMES = { resident: 'Resident', manager: 'Manager', board_member: 'Board member' }

export default function App() {
  const [userId, setUserId] = useState(null)

  function choose(event) {
    const id = event.target.value === '' ? null : Number(event.target.value)
    data.setCurrentUser(id)
    setUserId(id)
  }

  const memberships = userId === null ? [] : membershipsOf(userId)
  return (
    <>
      <a className="skip-link" href="#main">
        Skip to content
      </a>
      <header className="app-header">
        <div className="app-header__inner">
          <h1>CommunityConnect</h1>
          <label className="field">
            <span className="field__label">Signed in as</span>
            <select aria-label="User" value={userId ?? ''} onChange={choose}>
              <option value="">Choose a user</option>
              {USERS.map((u) => (
                <option key={u.id} value={u.id}>
                  {u.name}
                </option>
              ))}
              <optgroup label="Optional demo admin">
                <option value={OPTIONAL_ADMIN.id}>{OPTIONAL_ADMIN.name}</option>
              </optgroup>
            </select>
          </label>
        </div>
      </header>
      <main id="main" className="container">
        {userId === null && <p className="empty">Choose a user to start.</p>}
        {memberships.some((m) => m.role === 'admin') && <EstatePanel key={`estate-${userId}`} />}
        {memberships.filter((m) => m.role !== 'admin').map((m) => (
          <section
            key={`${m.community}-${m.role}`}
            className={`membership membership--${m.role}`}
            aria-label={`${m.role} in community ${m.community}`}
          >
            {/* Review (production readiness, S-3, E-3): every area names its community. */}
            <h2 className="membership__title">
              {communityName(m.community)}
              <span className="membership__role">
                {' · '}
                {ROLE_NAMES[m.role] ?? m.role}
                {m.unit ? `, unit ${unitLabel(m.unit)}` : ''}
              </span>
            </h2>
            {m.role === 'resident' && (
              <>
                <RequestsPanel key={`r-${userId}`} communityId={m.community} />
                <SchedulePanel key={`s-${userId}`} communityId={m.community} />
                <PaymentsPanel key={`p-${userId}`} communityId={m.community} />
              </>
            )}
            {m.role === 'manager' && (
              <>
                <ManagerRequestsPanel key={`mr-${userId}`} communityId={m.community} />
                <PaymentsPanel key={`p-${userId}`} communityId={m.community} />
                <ManagerPanel key={`m-${userId}`} communityId={m.community} />
              </>
            )}
            {m.role !== 'resident' && m.role !== 'manager' && (
              <p className="card note">Your role ({m.role}) has nothing to do here (S-6 OQ4).</p>
            )}
          </section>
        ))}
      </main>
    </>
  )
}
