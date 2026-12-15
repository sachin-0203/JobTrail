import { useMutation } from '@tanstack/react-query'
import ErrorMessage from './ErrorMessage.jsx'
import FormField from './FormField.jsx'

// Shared by Login and Register. `fields` are FormField props.
export default function AuthForm({ title, fields, submitLabel, onSubmit, footer, notice }) {
  const mutation = useMutation({ mutationFn: onSubmit })
  const errors = mutation.error?.data ?? {}
  const hasFieldErrors = fields.some((field) => errors[field.name])

  function handleSubmit(event) {
    event.preventDefault()
    mutation.mutate(Object.fromEntries(new FormData(event.currentTarget)))
  }

  return (
    <main className="mx-auto flex min-h-dvh w-full max-w-sm flex-col justify-center p-4">
      <p className="text-sm font-medium text-indigo-600">Job Tracker</p>
      <h1 className="mb-6 text-2xl font-semibold">{title}</h1>
      <form onSubmit={handleSubmit} noValidate className="flex flex-col gap-4">
        {notice && !mutation.isError && (
          <p role="status" className="rounded-lg bg-green-50 px-3 py-2 text-sm text-green-800">
            {notice}
          </p>
        )}
        {mutation.isError && !hasFieldErrors && (
          <ErrorMessage>{mutation.error.message}</ErrorMessage>
        )}
        {fields.map((field) => (
          <FormField key={field.name} errors={errors[field.name]} {...field} />
        ))}
        <button type="submit" className="btn-primary" disabled={mutation.isPending}>
          {mutation.isPending ? 'Please wait…' : submitLabel}
        </button>
      </form>
      <p className="mt-6 text-center text-sm text-slate-600">{footer}</p>
    </main>
  )
}
