import { STATUSES } from './constants.js'

export default function StatusChip({ status }) {
  const { label, color } = STATUSES.find((option) => option.value === status)
  return (
    <span className={`rounded-full px-2.5 py-1 text-xs font-medium whitespace-nowrap ${color}`}>
      {label}
    </span>
  )
}
