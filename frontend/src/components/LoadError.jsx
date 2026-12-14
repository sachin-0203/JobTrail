import ErrorMessage from './ErrorMessage.jsx'

export default function LoadError({ message, onRetry }) {
  return (
    <div className="flex flex-col items-start gap-3">
      <ErrorMessage>{message}</ErrorMessage>
      <button type="button" className="btn-secondary" onClick={onRetry}>
        Try again
      </button>
    </div>
  )
}
