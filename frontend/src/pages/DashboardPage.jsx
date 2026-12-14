import { useMutation } from '@tanstack/react-query'
import { useAuth } from '../auth/AuthContext.jsx'
import ErrorMessage from '../components/ErrorMessage.jsx'

export default function DashboardPage() {
  const { user, logout } = useAuth()
  const mutation = useMutation({ mutationFn: logout, networkMode: 'always' })

  return (
    <main className="mx-auto flex max-w-3xl flex-col items-start gap-4 p-4 sm:p-8">
      <h1 className="max-w-full text-2xl font-semibold break-words">Welcome, {user.name}</h1>
      {mutation.isError && <ErrorMessage>{mutation.error.message}</ErrorMessage>}
      <button
        type="button"
        className="btn-primary"
        disabled={mutation.isPending}
        onClick={() => mutation.mutate()}
      >
        {mutation.isPending ? 'Logging out…' : 'Log out'}
      </button>
    </main>
  )
}
