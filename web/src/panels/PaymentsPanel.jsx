// S-6 AC-19 to AC-22: the payment history for one month. A resident sees their own unit; a
// manager sees every unit of the community (D8, INV-16).
import { useState } from 'react'
import * as data from '../api/data.js'
import { unitLabel } from '../demo.js'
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
    <div>
      <h2>Payment history</h2>
      <form onSubmit={show} aria-label="Payment history">
        <label>
          Month <input value={month} onChange={(e) => setMonth(e.target.value)} size={8} />
        </label>{' '}
        <button type="submit">Show payments</button>
      </form>
      <Message result={result} />
      {payments && payments.length === 0 && <p>No payments for {month}.</p>}
      {payments && payments.length > 0 && (
        <table aria-label="Payments">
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
                <td>{unitLabel(p.unit_id)}</td>
                <td>{p.billing_month}</td>
                <td>${(p.amount_cents / 100).toFixed(2)}</td>
                <td>{p.method}</td>
                <td>{p.status}</td>
                <td>{p.attempt}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  )
}
