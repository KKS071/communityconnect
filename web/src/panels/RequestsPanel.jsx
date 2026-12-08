// S-1: submit a maintenance request and see your own requests (AC-1 to AC-6).
import { useEffect, useState } from 'react'
import * as data from '../api/data.js'
import { CATEGORIES, communityName } from '../demo.js'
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
    <div>
      <h2>Maintenance requests — {communityName(communityId)}</h2>
      <form onSubmit={submit} aria-label="New request">
        <label>
          Category{' '}
          <select value={category} onChange={(e) => setCategory(e.target.value)}>
            {CATEGORIES.map((c) => (
              <option key={c}>{c}</option>
            ))}
          </select>
        </label>{' '}
        <label>
          Description{' '}
          <input value={description} onChange={(e) => setDescription(e.target.value)} />
        </label>{' '}
        <button type="submit">Submit request</button>
      </form>
      <Message result={result} />
      {requests.length === 0 ? (
        <p>No requests yet.</p>
      ) : (
        <ul aria-label="My requests">
          {requests.map((r) => (
            <li key={r.id}>
              #{r.id} {r.category}: {r.description} — <strong>{r.status}</strong>
            </li>
          ))}
        </ul>
      )}
      <form onSubmit={lookUp} aria-label="Look up a request">
        <label>
          Request id <input value={lookupId} onChange={(e) => setLookupId(e.target.value)} />
        </label>{' '}
        <button type="submit">Look up</button>
      </form>
      {found && found.ok && (
        <p aria-label="Looked-up request">
          #{found.data.id} {found.data.category}: {found.data.description} — {found.data.status}
        </p>
      )}
      <Message result={found} />
    </div>
  )
}
