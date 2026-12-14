import { useMutation, useQueryClient } from '@tanstack/react-query'
import ErrorMessage from '../components/ErrorMessage.jsx'
import FormField from '../components/FormField.jsx'
import Options from '../components/Options.jsx'
import { roundToPayload, saveRound } from './api.js'
import { RESULTS } from './constants.js'

// Without a `round` the form adds a new one.
export default function RoundForm({ applicationId, round, onClose }) {
  const queryClient = useQueryClient()
  const mutation = useMutation({
    mutationFn: (payload) => saveRound(applicationId, round?.id, payload),
    onSuccess: async () => {
      await queryClient.invalidateQueries({ queryKey: ['applications'] })
      onClose()
    },
  })
  const isFieldError = mutation.error?.status === 400

  function handleSubmit(event) {
    event.preventDefault()
    mutation.mutate(roundToPayload(new FormData(event.currentTarget)))
  }

  const field = (name) => ({
    name,
    id: `round-${round?.id ?? 'new'}-${name}`,
    defaultValue: round?.[name] ?? '',
    errors: isFieldError ? mutation.error.data?.[name] : undefined,
    required: false,
  })

  return (
    <form
      onSubmit={handleSubmit}
      aria-label={round ? `Edit ${round.name}` : 'Add round'}
      className="flex flex-col gap-4 rounded-xl border border-slate-200 bg-white p-4"
    >
      <div className="grid gap-4 sm:grid-cols-2">
        <FormField label="Round name (required)" {...field('name')} required autoFocus maxLength={200} />
        <FormField
          as="select"
          label="Result"
          {...field('result')}
          defaultValue={round?.result ?? 'not_scheduled'}
        >
          <Options options={RESULTS} />
        </FormField>
        <FormField
          label="Date"
          type="date"
          {...field('date')}
          hint="A Scheduled round needs a date to show under upcoming rounds."
        />
        <FormField label="Time" type="time" {...field('time')} />
      </div>
      <FormField as="textarea" label="Round notes" rows={3} {...field('notes')} />

      {mutation.isError && !isFieldError && <ErrorMessage>{mutation.error.message}</ErrorMessage>}
      <div className="flex justify-end gap-2">
        <button type="button" className="btn-secondary" onClick={onClose}>
          Cancel
        </button>
        <button type="submit" className="btn-primary" disabled={mutation.isPending}>
          {mutation.isPending ? 'Saving…' : 'Save round'}
        </button>
      </div>
    </form>
  )
}
