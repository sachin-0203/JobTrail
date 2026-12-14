import { useMutation, useQueryClient } from '@tanstack/react-query'
import { useState } from 'react'
import ErrorMessage from '../components/ErrorMessage.jsx'
import { addTypicalRounds, moveId, reorderRounds } from './api.js'
import RoundForm from './RoundForm.jsx'
import RoundItem from './RoundItem.jsx'

export default function Timeline({ applicationId, rounds }) {
  const [isAdding, setIsAdding] = useState(false)
  const queryClient = useQueryClient()
  // Returning the promise keeps the buttons disabled until the new order is on screen.
  // After an error the reload shows what is really saved.
  const reload = () => queryClient.invalidateQueries({ queryKey: ['applications'] })
  const reorder = useMutation({
    mutationFn: (ids) => reorderRounds(applicationId, ids),
    onSettled: reload,
  })
  const typical = useMutation({
    mutationFn: () => addTypicalRounds(applicationId),
    onSettled: reload,
  })
  const ids = rounds.map((round) => round.id)

  return (
    <section aria-labelledby="timeline-title" className="flex flex-col gap-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h2 id="timeline-title" className="text-xl font-semibold">
          Interview rounds
        </h2>
        <div className="flex flex-wrap gap-2">
          <button
            type="button"
            className="btn-secondary text-sm"
            disabled={typical.isPending}
            onClick={() => typical.mutate()}
          >
            {typical.isPending ? 'Adding…' : 'Add typical rounds'}
          </button>
          <button
            type="button"
            className="btn-primary text-sm"
            disabled={isAdding}
            onClick={() => setIsAdding(true)}
          >
            Add round
          </button>
        </div>
      </div>

      {typical.isError && <ErrorMessage>{typical.error.message}</ErrorMessage>}
      {reorder.isError && (
        <ErrorMessage>
          {reorder.error.status === 400
            ? 'The rounds changed in the meantime. Please try again.'
            : reorder.error.message}
        </ErrorMessage>
      )}

      {rounds.length === 0 && !isAdding && (
        <p className="rounded-xl border border-dashed border-slate-300 px-4 py-10 text-center text-slate-600">
          No rounds yet. Add one, or start with the typical rounds.
        </p>
      )}
      <ol>
        {rounds.map((round, index) => (
          <RoundItem
            key={round.id}
            applicationId={applicationId}
            round={round}
            position={index + 1}
            isLast={index === rounds.length - 1}
            isMoving={reorder.isPending}
            onMove={(step) => reorder.mutate(moveId(ids, index, step))}
          />
        ))}
      </ol>
      {isAdding && <RoundForm applicationId={applicationId} onClose={() => setIsAdding(false)} />}
    </section>
  )
}
