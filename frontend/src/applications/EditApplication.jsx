import { useQuery } from '@tanstack/react-query'
import ErrorMessage from '../components/ErrorMessage.jsx'
import { fetchApplication } from './api.js'
import ApplicationForm from './ApplicationForm.jsx'

// Loads the application first, so a link to it works even if it is not on the current page.
export default function EditApplication({ id, onCancel, onSaved }) {
  const { data, error, isPending, isError, refetch } = useQuery({
    queryKey: ['application', id],
    queryFn: () => fetchApplication(id),
    // Always open the form with the latest saved values, and leave it alone while it is open.
    gcTime: 0,
    staleTime: Infinity,
  })

  if (isPending) return <p role="status">Loading application…</p>
  if (isError) {
    const isMissing = error.status === 404
    return (
      <div className="flex flex-col gap-4">
        <ErrorMessage>
          {isMissing ? 'This application does not exist or was deleted.' : error.message}
        </ErrorMessage>
        <div className="flex justify-end gap-2">
          <button type="button" className="btn-secondary" onClick={onCancel}>
            Close
          </button>
          {!isMissing && (
            <button type="button" className="btn-primary" onClick={() => refetch()}>
              Try again
            </button>
          )}
        </div>
      </div>
    )
  }
  return <ApplicationForm application={data} onCancel={onCancel} onSaved={onSaved} />
}
