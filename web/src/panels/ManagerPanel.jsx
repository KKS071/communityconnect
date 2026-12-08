// S-6 D37 (AC-21): record a manual payment; D36 (demo mode only): start a payment run.
import { useState } from 'react'
import * as data from '../api/data.js'
import { UNITS } from '../demo.js'
import Message from './Message.jsx'

export default function ManagerPanel({ communityId }) {
  const units = UNITS.filter((u) => u.community === communityId)
  const [unitId, setUnitId] = useState(units[0]?.id ?? '')
  const [month, setMonth] = useState(new Date().toISOString().slice(0, 7))
  const [today, setToday] = useState('')
  const [manual, setManual] = useState(null)
  const [run, setRun] = useState(null)

  async function record(event) {
    event.preventDefault()
    setManual(await data.recordManualPayment(communityId, Number(unitId), month))
  }

  async function startRun(event) {
    event.preventDefault()
    setRun(await data.runPayments(today === '' ? undefined : today))
  }

  return (
    <div className="card">
      <h2 className="card__title">Manager</h2>
      <form className="form form--inline" onSubmit={record} aria-label="Manual payment">
        <label className="field">
          <span className="field__label">Unit</span>
          <select value={unitId} onChange={(e) => setUnitId(e.target.value)}>
            {units.map((u) => (
              <option key={u.id} value={u.id}>
                {u.label}
              </option>
            ))}
          </select>
        </label>
        <label className="field">
          <span className="field__label">Billing month</span>
          <input value={month} placeholder="YYYY-MM" onChange={(e) => setMonth(e.target.value)} />
        </label>
        <div>
          <button type="submit" className="btn btn--primary">
            Record manual payment
          </button>
        </div>
      </form>
      {manual?.ok && <p role="status" className="alert alert--success">Recorded: {manual.data.billing_month}, {manual.data.status}</p>}
      <Message result={manual} />
      <form className="form form--inline" onSubmit={startRun} aria-label="Payment run">
        <label className="field">
          <span className="field__label">Run date (demo)</span>
          <input value={today} onChange={(e) => setToday(e.target.value)} placeholder="YYYY-MM-DD" />
        </label>
        <div>
          <button type="submit" className="btn btn--secondary">
            Start payment run
          </button>
        </div>
      </form>
      {run?.ok && (
        <p role="status" className="alert alert--success">
          Charged {run.data.charged}, failed {run.data.failed}, skipped {run.data.skipped}
        </p>
      )}
      <Message result={run} />
    </div>
  )
}
