// S-6 AC-19 to AC-22: the payment history for one month. A resident sees their own unit; a
// manager sees every unit of the community (D8, INV-16).
import { useState } from 'react'
import * as data from '../api/data.js'
import { unitLabel } from '../demo.js'
import Badge from './Badge.jsx'
import Message from './Message.jsx'

export default function PaymentsPanel({ communityId }) {
  const [month, setMonth] = useState(new Date().toISOString().slice(0, 7))
  const [payments, setPayments] = useState(null)
  const [result, setResult] = useState(null)

  async function show(event) {
    event.preventDefault()
    const res = await data.listPayments(communityId, month)
    setResult(res)
    setPayments(res.ok ? res.data : null)
  }

  return (
    <div className="card">
      <h2 className="card__title">Payment history</h2>
      <form className="form form--inline" onSubmit={show} aria-label="Payment history">
        <label className="field">
          <span className="field__label">Month</span>
          <input value={month} placeholder="YYYY-MM" onChange={(e) => setMonth(e.target.value)} />
        </label>
        <div>
          <button type="submit" className="btn btn--secondary">
            Show payments
          </button>
        </div>
      </form>
      <Message result={result} />
      {payments && payments.length === 0 && <p className="empty">No payments for {month}.</p>}
      {payments && payments.length > 0 && (
        <table className="table" aria-label="Payments">
          <thead>
            <tr>
              <th>Unit</th>
              <th>Month</th>
              <th>Amount</th>
              <th>Method</th>
              <th>Status</th>
              <th>Attempt</th>
            </tr>
          </thead>
          <tbody>
            {payments.map((p) => (
              <tr key={p.id}>
                <td data-label="Unit">{unitLabel(p.unit_id)}</td>
                <td data-label="Month">{p.billing_month}</td>
                <td data-label="Amount">${(p.amount_cents / 100).toFixed(2)}</td>
                <td data-label="Method">{p.method}</td>
                <td data-label="Status">
                  <Badge status={p.status} />
                </td>
                <td data-label="Attempt">{p.attempt}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  )
}
