import { useMutation, useQueryClient } from '@tanstack/react-query'
import { useState } from 'react'
import ErrorMessage from '../components/ErrorMessage.jsx'
import { formatDateAndTime } from '../utils/dates.js'
import { deleteRound } from './api.js'
import ResultChip from './ResultChip.jsx'
import RoundForm from './RoundForm.jsx'

const actionClass = 'rounded px-2 py-1.5 text-sm font-medium disabled:opacity-40'
const linkClass = `${actionClass} text-indigo-600 enabled:hover:bg-indigo-50`

function DeleteConfirmation({ round, onCancel }) {
  const queryClient = useQueryClient()
  const mutation = useMutation({
    mutationFn: () => deleteRound(round.id),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['applications'] }),
  })

  return (
    <div
      role="group"
      aria-label={`Confirm deleting ${round.name}`}
      className="mt-3 flex flex-col gap-3 rounded-lg bg-red-50 p-3"
    >
      <p className="text-sm">Delete this round? This cannot be undone.</p>
      {mutation.isError && <ErrorMessage>{mutation.error.message}</ErrorMessage>}
      <div className="flex gap-2">
        <button type="button" autoFocus className="btn-secondary text-sm" onClick={onCancel}>
          Cancel
        </button>
        <button
          type="button"
          className="btn-danger text-sm"
          disabled={mutation.isPending}
          onClick={() => mutation.mutate()}
        >
          {mutation.isPending ? 'Deleting…' : 'Delete round'}
        </button>
      </div>
    </div>
  )
}

// `position` counts from 1. `onMove` gets -1 for up and 1 for down.
export default function RoundItem({ applicationId, round, position, isLast, isMoving, onMove }) {
  const [mode, setMode] = useState('view') // 'view', 'edit' or 'delete'
  const showRound = () => setMode('view')

  return (
    <li className="relative pb-6 pl-12 last:pb-0">
      {!isLast && <span aria-hidden className="absolute top-8 bottom-0 left-4 w-px bg-slate-300" />}
      <span className="absolute top-0 left-0 flex size-8 items-center justify-center rounded-full bg-indigo-600 text-sm font-semibold text-white">
        {position}
      </span>
      {mode === 'edit' ? (
        <RoundForm applicationId={applicationId} round={round} onClose={showRound} />
      ) : (
        <div className="rounded-xl border border-slate-200 bg-white p-4">
          <div className="flex flex-wrap items-start justify-between gap-2">
            <h3 className="min-w-0 font-medium break-words">{round.name}</h3>
            <ResultChip result={round.result} />
          </div>
          <p className="text-sm text-slate-600">
            {formatDateAndTime(round.date, round.time) || 'No date yet'}
          </p>
          {round.notes && (
            <p className="mt-2 text-sm break-words whitespace-pre-wrap">{round.notes}</p>
          )}
          {mode === 'delete' ? (
            <DeleteConfirmation round={round} onCancel={showRound} />
          ) : (
            <div className="mt-2 -ml-2 flex flex-wrap gap-1">
              <button
                type="button"
                aria-label={`Move ${round.name} up`}
                className={linkClass}
                disabled={isMoving || position === 1}
                onClick={() => onMove(-1)}
              >
                Up
              </button>
              <button
                type="button"
                aria-label={`Move ${round.name} down`}
                className={linkClass}
                disabled={isMoving || isLast}
                onClick={() => onMove(1)}
              >
                Down
              </button>
              <button
                type="button"
                aria-label={`Edit ${round.name}`}
                className={linkClass}
                onClick={() => setMode('edit')}
              >
                Edit
              </button>
              <button
                type="button"
                aria-label={`Delete ${round.name}`}
                className={`${actionClass} text-red-700 hover:bg-red-50`}
                onClick={() => setMode('delete')}
              >
                Delete
              </button>
            </div>
          )}
        </div>
      )}
    </li>
  )
}
