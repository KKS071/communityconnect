// S-6 AC-18: create and see your unit's payment schedule. The token is never shown (INV-8).
import { useEffect, useState } from 'react'
import * as data from '../api/data.js'
import { METHODS } from '../demo.js'
import Message from './Message.jsx'

export default function SchedulePanel({ communityId }) {
  const [schedule, setSchedule] = useState(null)
  const [method, setMethod] = useState(METHODS[0])
  const [day, setDay] = useState('5')
  const [token, setToken] = useState('')
  const [result, setResult] = useState(null)

  async function refresh() {
    const res = await data.getMySchedule(communityId)
    setSchedule(res.ok ? res.data : null)
    // 404 is the normal "no schedule yet" answer (S-6 D22); any other error shows its message
    // instead of looking like an empty schedule (contract check 5c, finding 2).
    if (!res.ok && res.status !== 404) setResult(res)
  }

  useEffect(() => {
    refresh()
  }, [communityId])

  async function create(event) {
    event.preventDefault()
    const res = await data.createSchedule(communityId, {
      method,
      day_of_month: Number(day),
      token,
    })
    setResult(res)
    if (res.ok) await refresh()
  }

  return (
    <div>
      <h2>Payment schedule</h2>
      {schedule ? (
        <p aria-label="My schedule">
          Scheduled: day {schedule.day_of_month} of each month, {schedule.method}
          {schedule.active ? '' : ' (inactive)'}
        </p>
      ) : (
        <form onSubmit={create} aria-label="New schedule">
          <label>
            Method{' '}
            <select value={method} onChange={(e) => setMethod(e.target.value)}>
              {METHODS.map((m) => (
                <option key={m}>{m}</option>
              ))}
            </select>
          </label>{' '}
          <label>
            Day <input value={day} onChange={(e) => setDay(e.target.value)} size={3} />
          </label>{' '}
          <label>
            Payment token <input value={token} onChange={(e) => setToken(e.target.value)} />
          </label>{' '}
          <button type="submit">Create schedule</button>
        </form>
      )}
      <Message result={result} />
    </div>
  )
}
