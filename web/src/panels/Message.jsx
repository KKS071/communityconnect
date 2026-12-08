// Shows the API's own message for an error (backend-design §3: every error is {"detail": ...}).
export default function Message({ result }) {
  if (!result) return null
  if (result.ok) return null
  return (
    <p role="alert" className="alert">
      {result.detail}
    </p>
  )
}
