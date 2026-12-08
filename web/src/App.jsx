// The CommunityConnect page (S-1 FA-1, S-6 FA-1/FA-2; ADR 0005). Every call goes through
// ./api/data.js. The user selector stands in for sign-in; it is not authentication (S-1 §3).
import { useState } from 'react'
import * as data from './api/data.js'
import { USERS, membershipsOf } from './demo.js'
import RequestsPanel from './panels/RequestsPanel.jsx'
import SchedulePanel from './panels/SchedulePanel.jsx'
import PaymentsPanel from './panels/PaymentsPanel.jsx'
import ManagerPanel from './panels/ManagerPanel.jsx'

export default function App() {
  const [userId, setUserId] = useState(null)

  function choose(event) {
    const id = event.target.value === '' ? null : Number(event.target.value)
    data.setCurrentUser(id)
    setUserId(id)
  }

  const memberships = userId === null ? [] : membershipsOf(userId)
  return (
    <main>
      <h1>CommunityConnect</h1>
      <label>
        Signed in as{' '}
        <select aria-label="User" value={userId ?? ''} onChange={choose}>
          <option value="">Choose a user</option>
          {USERS.map((u) => (
            <option key={u.id} value={u.id}>
              {u.name}
            </option>
          ))}
        </select>
      </label>
      {userId === null && <p>Choose a user to start.</p>}
      {memberships.map((m) => (
        <section key={`${m.community}-${m.role}`} aria-label={`${m.role} in community ${m.community}`}>
          {m.role === 'resident' && (
            <>
              <RequestsPanel key={`r-${userId}`} communityId={m.community} />
              <SchedulePanel key={`s-${userId}`} communityId={m.community} />
              <PaymentsPanel key={`p-${userId}`} communityId={m.community} />
            </>
          )}
          {m.role === 'manager' && (
            <>
              <PaymentsPanel key={`p-${userId}`} communityId={m.community} />
              <ManagerPanel key={`m-${userId}`} communityId={m.community} />
            </>
          )}
          {m.role !== 'resident' && m.role !== 'manager' && (
            <p>Your role ({m.role}) has nothing to do here (S-6 OQ4).</p>
          )}
        </section>
      ))}
    </main>
  )
}
