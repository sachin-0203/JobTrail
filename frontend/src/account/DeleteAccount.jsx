import { useMutation } from '@tanstack/react-query'
import { useState } from 'react'
import { useAuth } from '../auth/AuthContext.jsx'
import ErrorMessage from '../components/ErrorMessage.jsx'
import FormField from '../components/FormField.jsx'

export default function DeleteAccount() {
  const { deleteAccount } = useAuth()
  const [isConfirming, setIsConfirming] = useState(false)
  const mutation = useMutation({ mutationFn: deleteAccount })
  const isFieldError = mutation.error?.status === 400

  function handleSubmit(event) {
    event.preventDefault()
    mutation.mutate(Object.fromEntries(new FormData(event.currentTarget)))
  }

  function cancel() {
    mutation.reset()
    setIsConfirming(false)
  }

  if (!isConfirming) {
    return (
      <button type="button" className="btn-danger self-start" onClick={() => setIsConfirming(true)}>
        Delete my account
      </button>
    )
  }

  return (
    <form onSubmit={handleSubmit} className="flex flex-col gap-4 rounded-lg bg-red-50 p-4">
      <p className="font-medium">Delete your account and everything in it?</p>
      <p className="text-sm">
        All your applications, rounds, companies and saved job posts will be deleted. This cannot
        be undone. You may want to download your CSV first.
      </p>
      <FormField
        label="Enter your password to confirm"
        name="password"
        type="password"
        autoComplete="current-password"
        autoFocus
        errors={isFieldError ? mutation.error.data?.password : undefined}
      />
      {mutation.isError && !isFieldError && <ErrorMessage>{mutation.error.message}</ErrorMessage>}
      <div className="flex flex-wrap gap-2">
        <button type="button" className="btn-secondary" onClick={cancel}>
          Cancel
        </button>
        <button type="submit" className="btn-danger" disabled={mutation.isPending}>
          {mutation.isPending ? 'Deleting…' : 'Delete everything'}
        </button>
      </div>
    </form>
  )
}
