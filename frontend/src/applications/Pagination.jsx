import { PAGE_SIZE } from './constants.js'

export default function Pagination({ page, count, onChange }) {
  const pages = Math.ceil(count / PAGE_SIZE)
  return (
    <nav aria-label="Pages" className="flex items-center justify-between gap-2">
      <p className="text-sm text-slate-600">
        Page {page} of {pages} · {count} total
      </p>
      <div className="flex gap-2">
        <button
          type="button"
          className="btn-secondary text-sm"
          disabled={page <= 1}
          onClick={() => onChange(page - 1)}
        >
          Previous
        </button>
        <button
          type="button"
          className="btn-secondary text-sm"
          disabled={page >= pages}
          onClick={() => onChange(page + 1)}
        >
          Next
        </button>
      </div>
    </nav>
  )
}
