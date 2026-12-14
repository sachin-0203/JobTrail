// Values match the choices in backend/jobs/models.py.
export const STATUSES = [
  { value: 'saved', label: 'Saved', color: 'bg-slate-100 text-slate-700' },
  { value: 'applied', label: 'Applied', color: 'bg-blue-100 text-blue-800' },
  { value: 'in_process', label: 'In process', color: 'bg-amber-100 text-amber-900' },
  { value: 'offer', label: 'Offer', color: 'bg-green-100 text-green-800' },
  { value: 'rejected', label: 'Rejected', color: 'bg-red-100 text-red-800' },
  { value: 'withdrawn', label: 'Withdrawn', color: 'bg-purple-100 text-purple-800' },
  { value: 'no_response', label: 'No response', color: 'bg-stone-200 text-stone-800' },
]

export const WORK_MODES = [
  { value: 'remote', label: 'Remote' },
  { value: 'hybrid', label: 'Hybrid' },
  { value: 'on_site', label: 'On-site' },
]

export const PAGE_SIZE = 20 // Matches backend/jobs/pagination.py.
