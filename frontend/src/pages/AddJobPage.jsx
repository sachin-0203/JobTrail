import { useMutation } from '@tanstack/react-query'
import { useEffect, useRef, useState } from 'react'
import { useNavigate } from 'react-router'
import ApplicationForm from '../applications/ApplicationForm.jsx'
import ErrorMessage from '../components/ErrorMessage.jsx'
import {
  extractErrorMessage,
  extractJob,
  MAX_TEXT_LENGTH,
  roundsToPayload,
} from '../extraction/api.js'
import ExtractedRounds from '../extraction/ExtractedRounds.jsx'
import JobInput from '../extraction/JobInput.jsx'

export default function AddJobPage() {
  const navigate = useNavigate()
  const formTitleRef = useRef(null)
  const [text, setText] = useState('')
  const [image, setImage] = useState(null)
  // The open form: null, or { id, suggestion }. A new id starts a fresh form.
  const [form, setForm] = useState(null)
  const [rounds, setRounds] = useState([])

  function openForm(suggestion, newRounds) {
    setForm({ id: Date.now(), suggestion })
    setRounds(newRounds.map((round, index) => ({ ...round, key: index })))
  }

  const extraction = useMutation({
    mutationFn: extractJob,
    onSuccess: ({ rounds: newRounds, ...suggestion }) => openForm(suggestion, newRounds),
  })

  // On a phone the form opens below the screen, so move to it.
  useEffect(() => {
    if (!form) return
    formTitleRef.current.focus({ preventScroll: true })
    formTitleRef.current.scrollIntoView()
  }, [form])

  const isTooLong = text.length > MAX_TEXT_LENGTH
  const hasInput = Boolean(text.trim() || image)

  return (
    <>
      <h1 className="text-2xl font-semibold">Add job</h1>
      <div className={`grid items-start gap-6 ${form ? 'lg:grid-cols-2' : 'max-w-3xl'}`}>
        <section aria-label="Job post" className="flex min-w-0 flex-col gap-4">
          <JobInput
            text={text}
            onTextChange={setText}
            image={image}
            onImageChange={setImage}
            disabled={extraction.isPending}
          />
          {extraction.isError && (
            <ErrorMessage>
              {extractErrorMessage(extraction.error)} Your post is still here, so you can try again
              or fill the form manually.
            </ErrorMessage>
          )}
          <div className="flex flex-wrap gap-2">
            <button
              type="button"
              className="btn-primary"
              disabled={extraction.isPending || !hasInput || isTooLong}
              onClick={() => extraction.mutate({ text, image })}
            >
              {extraction.isPending ? 'Extracting…' : 'Extract details'}
            </button>
            {!form && (
              <button
                type="button"
                className="btn-secondary"
                disabled={extraction.isPending}
                onClick={() => openForm(null, [])}
              >
                Fill manually
              </button>
            )}
          </div>
          {extraction.isPending && (
            <p role="status" className="text-sm text-slate-600">
              Reading the job post. This can take up to 30 seconds.
            </p>
          )}
        </section>

        {form && (
          <section
            aria-labelledby="form-title"
            className="flex min-w-0 flex-col gap-4 rounded-xl border border-slate-200 bg-white p-4"
          >
            <h2
              id="form-title"
              ref={formTitleRef}
              tabIndex={-1}
              className="scroll-mt-4 text-xl font-semibold focus:outline-none"
            >
              Application details
            </h2>
            {form.suggestion && (
              <p className="rounded-lg bg-amber-50 px-3 py-2 text-sm text-amber-900">
                Check every field before saving.
              </p>
            )}
            <ApplicationForm
              key={form.id}
              suggestion={form.suggestion}
              emptyHint="Not found in the post"
              extraPayload={{
                rounds: roundsToPayload(rounds),
                source_text: isTooLong ? '' : text,
              }}
              renderExtra={(errors) =>
                form.suggestion && (
                  <ExtractedRounds rounds={rounds} errors={errors.rounds} onChange={setRounds} />
                )
              }
              onCancel={() => setForm(null)}
              onSaved={(saved) =>
                navigate('/applications', {
                  state: { duplicateOfId: saved.existing_application_id },
                })
              }
            />
          </section>
        )}
      </div>
    </>
  )
}
