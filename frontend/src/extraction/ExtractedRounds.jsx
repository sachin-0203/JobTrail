import FormField from '../components/FormField.jsx'
import Options from '../components/Options.jsx'
import { RESULTS } from '../rounds/constants.js'

// `errors` has the API errors by position, such as { 1: { date: ['…'] } }.
export default function ExtractedRounds({ rounds, errors = {}, onChange }) {
  function update(key, name, value) {
    onChange(rounds.map((round) => (round.key === key ? { ...round, [name]: value } : round)))
  }

  return (
    <fieldset className="flex flex-col gap-3">
      <legend className="mb-2 font-medium">Interview rounds</legend>
      {rounds.length === 0 && (
        <p className="text-sm text-slate-600">
          No rounds to save. You can add rounds later on the application page.
        </p>
      )}
      {rounds.map((round, index) => {
        // No `name`, so these inputs stay out of the application's own form data.
        const field = (name) => ({
          id: `round-${round.key}-${name}`,
          value: round[name],
          errors: errors[index]?.[name],
          required: false,
          onChange: (event) => update(round.key, name, event.target.value),
        })
        return (
          <div
            key={round.key}
            role="group"
            aria-label={`Round ${index + 1}`}
            className="rounded-lg border border-slate-200 p-3"
          >
            <div className="grid gap-3 sm:grid-cols-2">
              <FormField label="Round name" {...field('name')} required maxLength={200} />
              <FormField as="select" label="Result" {...field('result')}>
                <Options options={RESULTS} />
              </FormField>
              <FormField label="Date" type="date" {...field('date')} />
              <FormField label="Time" type="time" {...field('time')} />
            </div>
            <button
              type="button"
              aria-label={`Remove round ${index + 1}`}
              className="mt-2 -ml-2 rounded px-2 py-1.5 text-sm font-medium text-red-700 hover:bg-red-50"
              onClick={() => onChange(rounds.filter((other) => other.key !== round.key))}
            >
              Remove round
            </button>
          </div>
        )
      })}
    </fieldset>
  )
}
