import { useQuery, useQueryClient } from '@tanstack/react-query'
import { createContext, useCallback, useContext, useEffect, useState } from 'react'
import {
  apiRequest,
  publicRequest,
  refreshSession,
  setAccessToken,
  setSessionExpiredHandler,
} from '../api/client.js'
import ErrorMessage from '../components/ErrorMessage.jsx'
import LoadingScreen from '../components/LoadingScreen.jsx'

const AuthContext = createContext(null)
const ME_KEY = ['me']

// Returns the logged-in user, or null when there is no session.
async function restoreSession() {
  try {
    await refreshSession()
  } catch (error) {
    if (error.status === 401) return null
    throw error
  }
  return apiRequest('/auth/me')
}

export function AuthProvider({ children }) {
  const queryClient = useQueryClient()
  // A message for the Login page, such as after deleting the account.
  const [notice, setNotice] = useState(null)
  const session = useQuery({
    queryKey: ME_KEY,
    queryFn: restoreSession,
    staleTime: Infinity,
    retry: false,
  })

  const startSession = useCallback(
    ({ access, user }) => {
      setAccessToken(access)
      setNotice(null)
      queryClient.setQueryData(ME_KEY, user)
    },
    [queryClient],
  )

  const endSession = useCallback(() => {
    setAccessToken(null)
    queryClient.setQueryData(ME_KEY, null)
    // Drop cached data so the next user on this device never sees it.
    queryClient.removeQueries({ predicate: (query) => query.queryKey[0] !== ME_KEY[0] })
  }, [queryClient])

  useEffect(() => setSessionExpiredHandler(endSession), [endSession])

  if (session.isPending) return <LoadingScreen />
  if (session.isError) {
    return (
      <main className="mx-auto flex min-h-dvh max-w-sm flex-col justify-center gap-4 p-4">
        <ErrorMessage>{session.error.message}</ErrorMessage>
        <button type="button" className="btn-primary" onClick={() => session.refetch()}>
          Try again
        </button>
      </main>
    )
  }

  const value = {
    user: session.data,
    notice,
    login: async (form) =>
      startSession(await publicRequest('/auth/login', { method: 'POST', body: form })),
    register: async (form) =>
      startSession(await publicRequest('/auth/register', { method: 'POST', body: form })),
    logout: async () => {
      await publicRequest('/auth/logout', { method: 'POST' })
      endSession()
    },
    // The reply starts a new session, because the change ends all the old ones.
    changePassword: async (form) =>
      startSession(await apiRequest('/auth/change-password', { method: 'POST', body: form })),
    deleteAccount: async (form) => {
      await apiRequest('/auth/me', { method: 'DELETE', body: form })
      endSession()
      setNotice('Your account and all your data were deleted.')
    },
  }
  return <AuthContext value={value}>{children}</AuthContext>
}

export function useAuth() {
  return useContext(AuthContext)
}
