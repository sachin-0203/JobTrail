import { Component } from 'react'

// Shows a message instead of a blank page when a component crashes.
// React has no hook for this, so it has to be a class.
export default class ErrorBoundary extends Component {
  state = { hasError: false }

  static getDerivedStateFromError() {
    return { hasError: true }
  }

  render() {
    if (!this.state.hasError) return this.props.children
    return (
      <main className="mx-auto flex min-h-dvh max-w-md flex-col items-center justify-center gap-4 p-4 text-center">
        <h1 className="text-2xl font-semibold">Something went wrong</h1>
        <p className="text-slate-600">
          The page ran into a problem. Your saved data is safe. Reloading usually fixes it.
        </p>
        <div className="flex flex-wrap justify-center gap-2">
          <button type="button" className="btn-primary" onClick={() => window.location.reload()}>
            Reload the page
          </button>
          {/* A plain link, so the app starts fresh. */}
          <a href="/" className="btn-secondary">
            Go to the dashboard
          </a>
        </div>
      </main>
    )
  }
}
