import { Link } from 'react-router'

export default function NotFoundPage() {
  return (
    <main className="mx-auto flex min-h-dvh max-w-md flex-col items-center justify-center gap-4 p-4 text-center">
      <p className="font-medium text-indigo-600">404</p>
      <h1 className="text-2xl font-semibold">Page not found</h1>
      <p className="text-slate-600">The address may be mistyped, or the page has moved.</p>
      <Link to="/" className="btn-primary">
        Go to the dashboard
      </Link>
    </main>
  )
}
