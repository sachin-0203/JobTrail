import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router'
import { STATUSES } from '../applications/constants.js'
import StatusChip from '../applications/StatusChip.jsx'
import { useAuth } from '../auth/AuthContext.jsx'
import LoadError from '../components/LoadError.jsx'
import { fetchSummary, fetchUpcomingRounds } from '../rounds/api.js'
import ResultChip from '../rounds/ResultChip.jsx'
import { formatDateAndTime } from '../utils/dates.js'

function Loading({ children }) {
  return (
    <p role="status" className="py-6 text-center text-slate-600">
      {children}
    </p>
  )
}

function EmptyState({ children }) {
  return (
    <div className="flex flex-col items-center gap-3 rounded-xl border border-dashed border-slate-300 px-4 py-10 text-center text-slate-600">
      {children}
    </div>
  )
}

function CountCard({ label, count }) {
  return (
    <div className="flex flex-col rounded-xl border border-slate-200 bg-white p-4">
      <dt className="text-sm text-slate-600">{label}</dt>
      <dd className="text-2xl font-semibold">{count}</dd>
    </div>
  )
}

// Used by two sections, which share one request.
// Keys start with 'applications' so that changing an application refreshes them too.
function useSummary() {
  return useQuery({ queryKey: ['applications', 'summary'], queryFn: fetchSummary })
}

function StatusCounts() {
  const { data, error, isPending, refetch } = useSummary()
  if (isPending) return <Loading>Loading counts…</Loading>
  if (error) return <LoadError message={error.message} onRetry={refetch} />
  if (data.total === 0) {
    return (
      <EmptyState>
        <p>No applications yet. Your counts will show here.</p>
        <Link to="/applications" className="btn-primary">
          Go to applications
        </Link>
      </EmptyState>
    )
  }
  return (
    <dl className="grid grid-cols-2 gap-3 sm:grid-cols-4">
      <CountCard label="Total" count={data.total} />
      {STATUSES.map(({ value, label }) => (
        <CountCard key={value} label={label} count={data.by_status[value]} />
      ))}
    </dl>
  )
}

function DeadlinesSoon() {
  const { data, error, isPending, refetch } = useSummary()
  if (isPending) return <Loading>Loading deadlines…</Loading>
  if (error) return <LoadError message={error.message} onRetry={refetch} />
  if (data.deadlines_soon.length === 0) {
    return (
      <EmptyState>
        <p>No deadlines in the next 7 days.</p>
      </EmptyState>
    )
  }
  return (
    <ul className="divide-y divide-slate-200 overflow-hidden rounded-xl border border-slate-200 bg-white">
      {data.deadlines_soon.map((application) => (
        <li key={application.id}>
          <Link
            to={`/applications/${application.id}`}
            className="flex flex-wrap items-center justify-between gap-2 px-4 py-3 hover:bg-slate-50"
          >
            <span className="min-w-0 break-words">
              <span className="block font-medium">{application.company_name}</span>
              <span className="block text-sm text-slate-600">{application.role}</span>
            </span>
            <span className="flex items-center gap-3 text-sm">
              {formatDateAndTime(application.deadline)}
              <StatusChip status={application.status} />
            </span>
          </Link>
        </li>
      ))}
    </ul>
  )
}

function UpcomingRounds() {
  const { data, error, isPending, refetch } = useQuery({
    queryKey: ['applications', 'upcoming-rounds'],
    queryFn: fetchUpcomingRounds,
  })
  if (isPending) return <Loading>Loading upcoming rounds…</Loading>
  if (error) return <LoadError message={error.message} onRetry={refetch} />
  if (data.length === 0) {
    return (
      <EmptyState>
        <p>No upcoming rounds. Rounds marked Scheduled with a date show here.</p>
      </EmptyState>
    )
  }
  return (
    <ul className="divide-y divide-slate-200 overflow-hidden rounded-xl border border-slate-200 bg-white">
      {data.map((round) => (
        <li key={round.id}>
          <Link
            to={`/applications/${round.application_id}`}
            className="flex flex-wrap items-center justify-between gap-2 px-4 py-3 hover:bg-slate-50"
          >
            <span className="min-w-0 break-words">
              <span className="block font-medium">{round.name}</span>
              <span className="block text-sm text-slate-600">
                {round.role} at {round.company_name}
              </span>
            </span>
            <span className="flex items-center gap-3 text-sm">
              {formatDateAndTime(round.date, round.time)}
              <ResultChip result={round.result} />
            </span>
          </Link>
        </li>
      ))}
    </ul>
  )
}

export default function DashboardPage() {
  const { user } = useAuth()
  return (
    <>
      <h1 className="text-2xl font-semibold break-words">Welcome, {user.name}</h1>
      <section aria-labelledby="counts-title" className="flex flex-col gap-3">
        <h2 id="counts-title" className="text-lg font-semibold">
          Applications by status
        </h2>
        <StatusCounts />
      </section>
      <section aria-labelledby="deadlines-title" className="flex flex-col gap-3">
        <h2 id="deadlines-title" className="text-lg font-semibold">
          Deadlines in the next 7 days
        </h2>
        <DeadlinesSoon />
      </section>
      <section aria-labelledby="upcoming-title" className="flex flex-col gap-3">
        <h2 id="upcoming-title" className="text-lg font-semibold">
          Upcoming rounds
        </h2>
        <UpcomingRounds />
      </section>
    </>
  )
}
