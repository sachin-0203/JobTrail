// Always shows the label, so the meaning never depends on colour alone.
export default function Chip({ options, value }) {
  const { label, color } = options.find((option) => option.value === value)
  return (
    <span
      className={`inline-block rounded-full px-2.5 py-1 text-xs font-medium whitespace-nowrap ${color}`}
    >
      {label}
    </span>
  )
}
