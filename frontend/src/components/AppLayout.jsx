import { useMutation } from '@tanstack/react-query'
import { NavLink, Outlet } from 'react-router'
import { useAuth } from '../auth/AuthContext.jsx'
import ErrorMessage from './ErrorMessage.jsx'

function navLinkClass({ isActive }) {
  return `rounded-lg px-2 py-2 text-sm font-medium whitespace-nowrap sm:px-3 ${
    isActive ? 'bg-indigo-50 text-indigo-700' : 'text-slate-600 hover:bg-slate-100'
  }`
}

export default function AppLayout() {
  const { logout } = useAuth()
  const mutation = useMutation({ mutationFn: logout })

  return (
    <>
      <header className="border-b border-slate-200 bg-white">
        <nav
          aria-label="Main"
          className="mx-auto flex max-w-6xl flex-wrap items-center gap-1 px-2 py-2 sm:px-6"
        >
          <span className="mr-4 hidden font-semibold text-indigo-600 sm:inline">Job Tracker</span>
          <NavLink to="/" end className={navLinkClass}>
            Dashboard
          </NavLink>
          <NavLink to="/applications" className={navLinkClass}>
            Applications
          </NavLink>
          <NavLink to="/add-job" className={navLinkClass}>
            Add job
          </NavLink>
          <NavLink to="/account" className={navLinkClass}>
            Account
          </NavLink>
          <button
            type="button"
            className="ml-auto rounded-lg px-2 py-2 sm:px-3 text-sm font-medium whitespace-nowrap text-slate-600 hover:bg-slate-100 disabled:opacity-60"
            disabled={mutation.isPending}
            onClick={() => mutation.mutate()}
          >
            {mutation.isPending ? 'Logging out…' : 'Log out'}
          </button>
        </nav>
      </header>
      <main className="mx-auto flex max-w-6xl flex-col gap-4 p-4 sm:p-6">
        {mutation.isError && <ErrorMessage>{mutation.error.message}</ErrorMessage>}
        <Outlet />
      </main>
    </>
  )
}
