// S-1: submit a maintenance request and see your own requests (AC-1 to AC-6).
import { useEffect, useState } from 'react'
import * as data from '../api/data.js'
import { CATEGORIES, communityName } from '../demo.js'
import Badge from './Badge.jsx'
import Message from './Message.jsx'

export default function RequestsPanel({ communityId }) {
  const [requests, setRequests] = useState([])
  const [category, setCategory] = useState(CATEGORIES[0])
  const [description, setDescription] = useState('')
  const [result, setResult] = useState(null)
  const [lookupId, setLookupId] = useState('')
  const [found, setFound] = useState(null)

  async function refresh() {
    const res = await data.listRequests(communityId)
    if (res.ok) setRequests(res.data)
    else setResult(res)
  }

  useEffect(() => {
    refresh()
  }, [communityId])

  async function submit(event) {
    event.preventDefault()
    const res = await data.submitRequest(communityId, { category, description })
    setResult(res)
    if (res.ok) {
      setDescription('')
      await refresh()
    }
  }

  async function lookUp(event) {
    event.preventDefault()
    setFound(await data.getRequest(lookupId))
  }

  return (
    <div className="card">
      <h2 className="card__title">Maintenance requests — {communityName(communityId)}</h2>
      <form className="form" onSubmit={submit} aria-label="New request">
        <label className="field">
          <span className="field__label">Category</span>
          <select value={category} onChange={(e) => setCategory(e.target.value)}>
            {CATEGORIES.map((c) => (
              <option key={c}>{c}</option>
            ))}
          </select>
        </label>
        <label className="field">
          <span className="field__label">Description</span>
          <input value={description} onChange={(e) => setDescription(e.target.value)} />
        </label>
        <div>
          <button type="submit" className="btn btn--primary">
            Submit request
          </button>
        </div>
      </form>
      <Message result={result} />
      {requests.length === 0 ? (
        <p className="empty">No requests yet.</p>
      ) : (
        <ul className="list" aria-label="My requests">
          {requests.map((r) => (
            <li key={r.id}>
              #{r.id} {r.category}: {r.description} — <Badge status={r.status} />{' '}
              {/* AC-1: the list shows the request's date (its created_at, a UTC date). */}
              <time className="list__meta" dateTime={r.created_at}>
                {String(r.created_at).slice(0, 10)}
              </time>
            </li>
          ))}
        </ul>
      )}
      <form className="form form--inline" onSubmit={lookUp} aria-label="Look up a request">
        <label className="field">
          <span className="field__label">Request id</span>
          <input
            type="number"
            min="1"
            step="1"
            inputMode="numeric"
            value={lookupId}
            onChange={(e) => setLookupId(e.target.value)}
          />
        </label>
        <div>
          <button type="submit" className="btn btn--secondary">
            Look up
          </button>
        </div>
      </form>
      {found && found.ok && (
        <p className="summary" aria-label="Looked-up request">
          #{found.data.id} {found.data.category}: {found.data.description} — {found.data.status}
        </p>
      )}
      <Message result={found} />
    </div>
  )
}
