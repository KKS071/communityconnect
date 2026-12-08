// A status badge (docs/design-system.md): Open, In progress, Resolved, Paid, Pending, Failed.
export default function Badge({ status }) {
  const tone = String(status).toLowerCase().replace(/\s+/g, '-')
  return <strong className={`badge badge--${tone}`}>{status}</strong>
}
