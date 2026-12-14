import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useEffect, useRef } from 'react'
import ErrorMessage from '../components/ErrorMessage.jsx'
import FormField from '../components/FormField.jsx'
import { fetchCompanies, formToPayload, saveApplication } from './api.js'
import { STATUSES, WORK_MODES } from './constants.js'

function companyHint(companies) {
  if (companies.isPending) return 'Loading your companies…'
  if (companies.isError) return 'Could not load your companies. You can still type a name.'
  return undefined
}

function Options({ options }) {
  return options.map(({ value, label }) => (
    <option key={value} value={value}>
      {label}
    </option>
  ))
}

// Without an `application` the form adds a new one.
export default function ApplicationForm({ application, onCancel, onSaved }) {
  const formRef = useRef(null)
  const queryClient = useQueryClient()
  const companies = useQuery({ queryKey: ['companies'], queryFn: fetchCompanies })
  const mutation = useMutation({
    mutationFn: (payload) => saveApplication(application?.id, payload),
    onSuccess: (saved) => {
      queryClient.invalidateQueries({ queryKey: ['applications'] })
      queryClient.invalidateQueries({ queryKey: ['companies'] })
      onSaved(saved)
    },
  })
  const isFieldError = mutation.error?.status === 400

  // The form is long, so bring the first field with an error into view.
  useEffect(() => {
    if (isFieldError) formRef.current.querySelector('[aria-invalid=true]')?.focus()
  }, [isFieldError, mutation.error])

  function handleSubmit(event) {
    event.preventDefault()
    mutation.mutate(formToPayload(new FormData(event.currentTarget)))
  }

  const field = (name) => ({
    name,
    defaultValue: application?.[name] ?? '',
    errors: isFieldError ? mutation.error.data?.[name] : undefined,
    required: false,
  })

  return (
    <form ref={formRef} onSubmit={handleSubmit} className="flex flex-col gap-4">
      <div className="grid gap-4 sm:grid-cols-2">
        <FormField
          label="Company (required)"
          {...field('company')}
          defaultValue={application?.company.name ?? ''}
          required
          maxLength={200}
          list="company-options"
          autoComplete="off"
          hint={companyHint(companies)}
        />
        <datalist id="company-options">
          {companies.data?.map((company) => (
            <option key={company.id} value={company.name} />
          ))}
        </datalist>
        <FormField label="Role (required)" {...field('role')} required maxLength={200} />
        <FormField
          as="select"
          label="Status"
          {...field('status')}
          defaultValue={application?.status ?? 'saved'}
        >
          <Options options={STATUSES} />
        </FormField>
        <FormField as="select" label="Work mode" {...field('work_mode')}>
          <option value="">Not set</option>
          <Options options={WORK_MODES} />
        </FormField>
        <FormField label="Location" {...field('location')} maxLength={200} />
        <FormField label="Experience" {...field('experience')} maxLength={200} />
        <FormField label="Salary" {...field('salary')} maxLength={200} />
        <FormField label="Link to job post" type="url" {...field('link')} maxLength={2000} />
        <FormField label="Applied on" type="date" {...field('applied_on')} />
        <FormField label="Deadline" type="date" {...field('deadline')} />
        <FormField label="Contact name" {...field('contact_name')} maxLength={150} />
        <FormField label="Contact email" type="email" {...field('email')} maxLength={254} />
        <FormField label="Contact phone" type="tel" {...field('phone')} maxLength={30} />
      </div>
      <FormField as="textarea" label="Skills" rows={2} {...field('skills')} />
      <FormField as="textarea" label="Notes" rows={4} {...field('notes')} />

      {mutation.isError && (
        <ErrorMessage>
          {isFieldError ? 'Please fix the fields marked in red.' : mutation.error.message}
        </ErrorMessage>
      )}
      <div className="flex justify-end gap-2">
        <button type="button" className="btn-secondary" onClick={onCancel}>
          Cancel
        </button>
        <button type="submit" className="btn-primary" disabled={mutation.isPending}>
          {mutation.isPending ? 'Saving…' : 'Save'}
        </button>
      </div>
    </form>
  )
}
