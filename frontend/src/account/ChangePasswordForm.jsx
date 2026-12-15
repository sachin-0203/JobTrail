import { useMutation } from '@tanstack/react-query'
import { useRef } from 'react'
import { useAuth } from '../auth/AuthContext.jsx'
import ErrorMessage from '../components/ErrorMessage.jsx'
import FormField from '../components/FormField.jsx'

export default function ChangePasswordForm() {
  const { changePassword } = useAuth()
  const formRef = useRef(null)
  const mutation = useMutation({
    mutationFn: changePassword,
    onSuccess: () => formRef.current.reset(),
  })
  const isFieldError = mutation.error?.status === 400
  const errors = (isFieldError && mutation.error.data) || {}

  function handleSubmit(event) {
    event.preventDefault()
    mutation.mutate(Object.fromEntries(new FormData(event.currentTarget)))
  }

  return (
    <form ref={formRef} onSubmit={handleSubmit} className="flex flex-col gap-4">
      <FormField
        label="Current password"
        name="old_password"
        type="password"
        autoComplete="current-password"
        errors={errors.old_password}
      />
      <FormField
        label="New password"
        name="new_password"
        type="password"
        autoComplete="new-password"
        hint="At least 8 characters. Your other devices will be logged out."
        errors={errors.new_password}
      />
      {mutation.isError && !isFieldError && <ErrorMessage>{mutation.error.message}</ErrorMessage>}
      {mutation.isSuccess && (
        <p role="status" className="rounded-lg bg-green-50 px-3 py-2 text-sm text-green-800">
          Your password was changed.
        </p>
      )}
      <button type="submit" className="btn-primary self-start" disabled={mutation.isPending}>
        {mutation.isPending ? 'Changing…' : 'Change password'}
      </button>
    </form>
  )
}
