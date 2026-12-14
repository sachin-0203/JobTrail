export default function LoadingScreen() {
  return (
    <main role="status" className="flex min-h-dvh flex-col items-center justify-center gap-3">
      <div className="size-8 animate-spin rounded-full border-4 border-slate-200 border-t-indigo-600" />
      <p className="text-slate-600">Loading…</p>
    </main>
  )
}
