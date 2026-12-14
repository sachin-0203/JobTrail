import { useQuery } from '@tanstack/react-query'
import { useState } from 'react'
import { Link, useParams } from 'react-router'
import { fetchApplication } from '../applications/api.js'
import { WORK_MODES } from '../applications/constants.js'
import EditApplication from '../applications/EditApplication.jsx'
import StatusChip from '../applications/StatusChip.jsx'
import ErrorMessage from '../components/ErrorMessage.jsx'
import LoadError from '../components/LoadError.jsx'
import Modal from '../components/Modal.jsx'
import Timeline from '../rounds/Timeline.jsx'
import { formatDateAndTime } from '../utils/dates.js'

const linkClass = 'text-indigo-600 underline'

function Detail({ label, wide, children }) {
  return (
    <div className={wide ? 'sm:col-span-2' : ''}>
      <dt className="text-sm text-slate-600">{label}</dt>
      <dd className="break-words whitespace-pre-wrap">
        {children || <span className="text-slate-500">–</span>}
      </dd>
    </div>
  )
}

function ApplicationFields({ application }) {
  const { email, phone, link } = application
  const workMode = WORK_MODES.find((option) => option.value === application.work_mode)?.label
  return (
    <dl className="grid gap-4 rounded-xl border border-slate-200 bg-white p-4 sm:grid-cols-2">
      <Detail label="Location">{application.location}</Detail>
      <Detail label="Work mode">{workMode}</Detail>
      <Detail label="Experience">{application.experience}</Detail>
      <Detail label="Salary">{application.salary}</Detail>
      <Detail label="Applied on">{formatDateAndTime(application.applied_on)}</Detail>
      <Detail label="Deadline">{formatDateAndTime(application.deadline)}</Detail>
      <Detail label="Contact name">{application.contact_name}</Detail>
      <Detail label="Contact email">
        {email && (
          <a href={`mailto:${email}`} className={linkClass}>
            {email}
          </a>
        )}
      </Detail>
      <Detail label="Contact phone">
        {phone && (
          <a href={`tel:${phone.replace(/[^0-9+]/g, '')}`} className={linkClass}>
            {phone}
          </a>
        )}
      </Detail>
      <Detail label="Job post">
        {link && (
          <a href={link} target="_blank" rel="noreferrer" className={`${linkClass} break-all`}>
            {link}
          </a>
        )}
      </Detail>
      <Detail label="Skills" wide>
        {application.skills}
      </Detail>
      <Detail label="Notes" wide>
        {application.notes}
      </Detail>
    </dl>
  )
}

export default function ApplicationDetailPage() {
  const { id } = useParams()
  const [isEditing, setIsEditing] = useState(false)
  const { data, error, isPending, refetch } = useQuery({
    queryKey: ['applications', 'detail', id],
    queryFn: () => fetchApplication(id),
  })
  const closeEdit = () => setIsEditing(false)

  function renderContent() {
    if (isPending) {
      return (
        <p role="status" className="py-12 text-center text-slate-600">
          Loading application…
        </p>
      )
    }
    if (error?.status === 404) {
      return <ErrorMessage>This application does not exist or was deleted.</ErrorMessage>
    }
    if (!data) return <LoadError message={error.message} onRetry={refetch} />
    return (
      <>
        {/* A failed reload keeps the page, so a half-filled form is not lost. */}
        {error && <LoadError message={`Could not reload: ${error.message}`} onRetry={refetch} />}
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div className="min-w-0">
            <h1 className="text-2xl font-semibold break-words">{data.company.name}</h1>
            <p className="mb-2 text-lg break-words text-slate-600">{data.role}</p>
            <StatusChip status={data.status} />
          </div>
          <button type="button" className="btn-primary" onClick={() => setIsEditing(true)}>
            Edit
          </button>
        </div>
        <div className="grid items-start gap-6 lg:grid-cols-2">
          <ApplicationFields application={data} />
          <Timeline applicationId={data.id} rounds={data.rounds} />
        </div>
        {isEditing && (
          <Modal title="Edit application" onClose={closeEdit}>
            <EditApplication id={id} onCancel={closeEdit} onSaved={closeEdit} />
          </Modal>
        )}
      </>
    )
  }

  return (
    <>
      <Link to="/applications" className="self-start text-sm font-medium text-indigo-600 underline">
        Back to applications
      </Link>
      {renderContent()}
    </>
  )
}
