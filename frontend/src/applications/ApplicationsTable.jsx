import { Link, useNavigate } from 'react-router'
import ResultChip from '../rounds/ResultChip.jsx'
import { formatDateAndTime } from '../utils/dates.js'
import { WORK_MODES } from './constants.js'
import StatusChip from './StatusChip.jsx'

const COLUMNS = [
  'Company and role',
  'Contact',
  'Location and work mode',
  'Experience',
  'Status',
  'Next or latest round',
  'Actions',
]

// Shows up to two lines in a cell, or a dash when both are empty.
function TwoLines({ first, second }) {
  if (!first && !second) return <span className="text-slate-500">–</span>
  return (
    <>
      {first && <div>{first}</div>}
      {second && <div className="text-slate-600">{second}</div>}
    </>
  )
}

function ApplicationRow({ application, onEdit, onDelete }) {
  const navigate = useNavigate()
  const { company, role, email, phone, location, link, next_round: nextRound } = application
  const detailPath = `/applications/${application.id}`
  const name = `${role} at ${company.name}`
  const workMode = WORK_MODES.find((option) => option.value === application.work_mode)?.label

  function handleRowClick(event) {
    // Links and buttons inside the row do their own thing, and so does selecting text.
    const isControl = event.target.closest('a, button')
    if (!isControl && !window.getSelection().toString()) navigate(detailPath)
  }

  return (
    <tr className="cursor-pointer align-top hover:bg-slate-50" onClick={handleRowClick}>
      <td className="max-w-64 px-4 py-3 break-words">
        <Link to={detailPath} className="font-medium hover:underline">
          {company.name}
        </Link>
        <div className="text-slate-600">{role}</div>
        {link && (
          <a
            href={link}
            target="_blank"
            rel="noreferrer"
            aria-label={`Job post for ${name}`}
            className="text-indigo-600 underline"
          >
            Job post
          </a>
        )}
      </td>
      <td className="max-w-56 px-4 py-3 break-words">
        <TwoLines
          first={email && <a href={`mailto:${email}`}>{email}</a>}
          second={phone && <a href={`tel:${phone.replace(/[^0-9+]/g, '')}`}>{phone}</a>}
        />
      </td>
      <td className="max-w-48 px-4 py-3 break-words">
        <TwoLines first={location} second={workMode} />
      </td>
      <td className="max-w-40 px-4 py-3 break-words">
        <TwoLines first={application.experience} />
      </td>
      <td className="px-4 py-3">
        <StatusChip status={application.status} />
      </td>
      <td className="max-w-56 px-4 py-3 break-words">
        <TwoLines
          first={nextRound?.name}
          second={nextRound && formatDateAndTime(nextRound.date, nextRound.time)}
        />
        {nextRound && <ResultChip result={nextRound.result} />}
      </td>
      <td className="px-4 py-3 whitespace-nowrap">
        <button
          type="button"
          aria-label={`Edit ${name}`}
          className="-my-1 rounded px-2 py-1.5 font-medium text-indigo-600 hover:bg-indigo-50"
          onClick={() => onEdit(application)}
        >
          Edit
        </button>
        <button
          type="button"
          aria-label={`Delete ${name}`}
          className="-my-1 rounded px-2 py-1.5 font-medium text-red-700 hover:bg-red-50"
          onClick={() => onDelete(application)}
        >
          Delete
        </button>
      </td>
    </tr>
  )
}

export default function ApplicationsTable({ applications, onEdit, onDelete }) {
  return (
    <div
      role="region"
      aria-label="Applications"
      tabIndex={0}
      className="overflow-x-auto rounded-xl border border-slate-200 bg-white"
    >
      <table className="w-full min-w-5xl text-left text-sm">
        <thead className="border-b border-slate-200 bg-slate-50 text-slate-600">
          <tr>
            {COLUMNS.map((column) => (
              <th key={column} scope="col" className="px-4 py-3 font-medium">
                {column}
              </th>
            ))}
          </tr>
        </thead>
        <tbody className="divide-y divide-slate-200">
          {applications.map((application) => (
            <ApplicationRow
              key={application.id}
              application={application}
              onEdit={onEdit}
              onDelete={onDelete}
            />
          ))}
        </tbody>
      </table>
    </div>
  )
}
