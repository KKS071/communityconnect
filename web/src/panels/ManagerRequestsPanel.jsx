// S-2: a manager sees a community's requests, oldest Open first, and moves each one forward
// (AC-7, AC-8, AC-39). Every row names its community and unit (S-3, E-3).
import { useEffect, useState } from 'react'
import * as data from '../api/data.js'
import { communityName } from '../demo.js'
import Badge from './Badge.jsx'
import Message from './Message.jsx'

// The one forward move offered for each status (S-2 D3: managers never move a request back).
const NEXT = {
  Open: { status: 'In progress', label: 'Start work' },
  'In progress': { status: 'Resolved', label: 'Mark resolved' },
}

export default function ManagerRequestsPanel({ communityId }) {
  const [requests, setRequests] = useState(null)
  const [result, setResult] = useState(null)

  async function refresh() {
    const res = await data.listManagerRequests(communityId)
    if (res.ok) setRequests(res.data)
    else setResult(res)
  }

  useEffect(() => {
    refresh()
  }, [communityId])

  async function move(requestId, status) {
    const res = await data.changeStatus(requestId, status)
    setResult(res)
    await refresh()
  }

  return (
    <div className="card">
      <h2 className="card__title">Requests — {communityName(communityId)}</h2>
      <Message result={result} />
      {requests && requests.length === 0 && <p className="empty">No requests yet.</p>}
      {requests && requests.length > 0 && (
        <ul className="list" aria-label="Community requests">
          {requests.map((r) => (
            <li key={r.id}>
              <span>
                #{r.id} {r.category}: {r.description} — <Badge status={r.status} />{' '}
                <span className="list__meta">
                  {r.community_name} · unit {r.unit_label} · {String(r.status_changed_at).slice(0, 10)}
                  {r.related_request_id ? ` · follow-up to #${r.related_request_id}` : ''}
                </span>
              </span>
              {NEXT[r.status] && (
                <button
                  type="button"
                  className="btn btn--secondary"
                  onClick={() => move(r.id, NEXT[r.status].status)}
                >
                  {NEXT[r.status].label}
                </button>
              )}
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}
