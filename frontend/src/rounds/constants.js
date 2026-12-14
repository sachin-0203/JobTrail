// Values match Round.Result in backend/jobs/models.py.
export const RESULTS = [
  { value: 'not_scheduled', label: 'Not scheduled', color: 'bg-slate-100 text-slate-700' },
  { value: 'scheduled', label: 'Scheduled', color: 'bg-blue-100 text-blue-800' },
  { value: 'waiting', label: 'Waiting', color: 'bg-amber-100 text-amber-900' },
  { value: 'cleared', label: 'Cleared', color: 'bg-green-100 text-green-800' },
  { value: 'not_cleared', label: 'Not cleared', color: 'bg-red-100 text-red-800' },
]
