// S-19: a fresh server snapshot, once per admin; every chart has a full text table.
import { lazy, Suspense, useCallback, useEffect, useRef, useState } from 'react'
import * as data from '../api/data.js'
import Message from './Message.jsx'

const money = (cents) => `$${(cents / 100).toFixed(2)}`
const statuses = [
  { key: 'open', name: 'Open', color: 'var(--color-open-fg)' },
  { key: 'in_progress', name: 'In progress', color: 'var(--color-progress-fg)' },
  { key: 'resolved', name: 'Resolved', color: 'var(--color-resolved-fg)' },
]
const tick = { fill: 'var(--color-text-muted)', fontSize: 12 }


// Load chart code only when an admin has chart data; tables are available immediately.
const StatusChart = lazy(async () => {
  const { Bar, BarChart, CartesianGrid, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis } = await import('recharts')
  return { default: function StatusChartContent({ rows }) {
    return (<ResponsiveContainer width="100%" height={280} minWidth={0} initialDimension={{ width: 640, height: 280 }}>
                    <BarChart data={rows} margin={{ top: 12, right: 12, bottom: 12, left: 0 }}>
                      <CartesianGrid stroke="var(--color-border)" strokeDasharray="3 3" vertical={false} />
                      <XAxis dataKey="community_name" tick={tick} />
                      <YAxis allowDecimals={false} tick={tick} width={40} />
                      <Tooltip /><Legend />
                      {statuses.map((status) => <Bar key={status.key} dataKey={status.key} name={status.name} fill={status.color} isAnimationActive={false} />)}
                    </BarChart>
                  </ResponsiveContainer>)
  } }
})
const PaidChart = lazy(async () => {
  const { CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } = await import('recharts')
  return { default: function PaidChartContent({ rows }) {
    return (<ResponsiveContainer width="100%" height={280} minWidth={0} initialDimension={{ width: 640, height: 280 }}>
                    <LineChart data={rows} margin={{ top: 12, right: 12, bottom: 12, left: 0 }}>
                      <CartesianGrid stroke="var(--color-border)" strokeDasharray="3 3" vertical={false} />
                      <XAxis dataKey="billing_month" tick={tick} />
                      <YAxis tickFormatter={(value) => `$${value / 100}`} tick={tick} width={65} />
                      <Tooltip formatter={(value) => [money(value), 'Recorded paid']} />
                      <Line type="linear" dataKey="amount_cents" name="Recorded paid" stroke="var(--color-primary)" strokeWidth={2} dot={{ r: 3 }} isAnimationActive={false} />
                    </LineChart>
                  </ResponsiveContainer>)
  } }
})

function ageLabel(bucket) {
  if (bucket.max_days_exclusive === null) return `${bucket.min_days}+ days`
  if (bucket.min_days === 0) return `Under ${bucket.max_days_exclusive} days`
  return `${bucket.min_days}–${bucket.max_days_exclusive - 1} days`
}

export default function EstatePanel() {
  const [state, setState] = useState({ pending: true, summary: null, result: null })
  const generation = useRef(0)
  const load = useCallback(async () => {
    const current = ++generation.current
    setState({ pending: true, summary: null, result: null })
    const result = await data.getEstateSummary()
    if (generation.current !== current) return
    setState({ pending: false, summary: result.ok ? result.data : null, result })
  }, [])
  useEffect(() => {
    load()
    return () => { generation.current += 1 }
  }, [load])

  const { pending, summary, result } = state
  const communities = summary?.communities ?? []
  const hasRequests = summary && Object.values(summary.totals.requests_by_status).some((n) => n > 0)
  const chartRows = communities.map((community) => ({
    community_name: community.community_name, ...community.requests_by_status,
  }))
  return (
    <section className="estate-panel stack" aria-label="Estate overview">
      <div className="estate-heading">
        <div>
          <span className="badge">Admin</span>
          <h2>Estate overview</h2>
          <p className="note">The communities you administer, in one current view.</p>
        </div>
        <button className="btn btn--secondary" type="button" disabled={pending} onClick={load}>
          {result && !result.ok ? 'Retry' : 'Refresh'}
        </button>
      </div>
      {pending && <p role="status">Loading estate summary</p>}
      <Message result={result} />
      {summary && (
        <>
          <p className="note">Last updated <time dateTime={summary.as_of}>{summary.as_of}</time></p>
          <dl className="estate-metrics">
            <div className="card"><dt>Communities served</dt><dd>{summary.totals.community_count}</dd></div>
            <div className="card"><dt>Units</dt><dd>{summary.totals.unit_count}</dd></div>
            <div className="card"><dt>Residents</dt><dd>{summary.totals.resident_count}</dd></div>
            <div className="card"><dt>Money recorded as paid</dt><dd>{money(summary.totals.paid_cents)}</dd></div>
          </dl>
          {communities.length === 0 && <p className="empty">No communities to display</p>}
          <div className="card estate-table-wrap">
            <table className="table">
              <caption>Communities served</caption>
              <thead><tr>
                <th scope="col">Community</th><th scope="col">Units</th><th scope="col">Residents</th>
                {statuses.map((status) => <th scope="col" key={status.key}>{status.name}</th>)}
                <th scope="col">Recorded paid</th>
              </tr></thead>
              <tbody>{communities.map((community) => <tr key={community.community_id}>
                <td data-label="Community">{community.community_name}</td>
                <td data-label="Units">{community.unit_count}</td>
                <td data-label="Residents">{community.resident_count}</td>
                {statuses.map((status) => <td data-label={status.name} key={status.key}>{community.requests_by_status[status.key]}</td>)}
                <td data-label="Recorded paid">{money(community.paid_cents)}</td>
              </tr>)}</tbody>
            </table>
          </div>
          <div className="estate-charts">
            <section className="card stack" aria-label="Request status overview">
              <h3>Work orders by status</h3>
              {hasRequests ? (
                <div className="estate-chart" role="group" aria-label="Requests by status chart">
                  <Suspense fallback={<p role="status">Loading chart</p>}><StatusChart rows={chartRows} /></Suspense>
                </div>
              ) : <p className="empty">No requests yet</p>}
              <table className="table">
                <caption>Requests by status</caption>
                <thead><tr><th scope="col">Community</th>{statuses.map((status) => <th scope="col" key={status.key}>{status.name}</th>)}</tr></thead>
                <tbody>{communities.map((community) => <tr key={community.community_id}>
                  <td data-label="Community">{community.community_name}</td>
                  {statuses.map((status) => <td data-label={status.name} key={status.key}>{community.requests_by_status[status.key]}</td>)}
                </tr>)}</tbody>
              </table>
            </section>
            <section className="card stack" aria-label="Paid amount overview">
              <h3>Money recorded as paid</h3>
              {summary.paid_by_month.length > 0 ? (
                <div className="estate-chart" role="group" aria-label="Paid amounts by month chart">
                  <Suspense fallback={<p role="status">Loading chart</p>}><PaidChart rows={summary.paid_by_month} /></Suspense>
                </div>
              ) : <p className="empty">No paid payments yet</p>}
              <table className="table">
                <caption>Money recorded as paid by month</caption>
                <thead><tr><th scope="col">Billing month</th><th scope="col">Recorded paid</th></tr></thead>
                <tbody>{summary.paid_by_month.map((month) => <tr key={month.billing_month}>
                  <td data-label="Billing month">{month.billing_month}</td>
                  <td data-label="Recorded paid">{money(month.amount_cents)}</td>
                </tr>)}</tbody>
              </table>
            </section>
          </div>
          <section className="card estate-table-wrap" aria-label="Active request age overview">
            <h3>Active work orders by age</h3>
            <p className="note">Elapsed days since creation for Open and In progress requests.</p>
            <table className="table">
              <caption>Active requests by age</caption>
              <thead><tr><th scope="col">Community</th>{summary.totals.requests_by_age.map((bucket) =>
                <th scope="col" key={bucket.min_days}>{ageLabel(bucket)}</th>)}</tr></thead>
              <tbody>{communities.map((community) => <tr key={community.community_id}>
                <td data-label="Community">{community.community_name}</td>
                {community.requests_by_age.map((bucket) => <td data-label={ageLabel(bucket)} key={bucket.min_days}>{bucket.count}</td>)}
              </tr>)}</tbody>
            </table>
          </section>
        </>
      )}
    </section>
  )
}
