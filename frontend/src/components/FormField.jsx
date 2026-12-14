import { useState } from 'react'

// `as` can be 'input', 'select' or 'textarea'. Options of a select go in `children`.
// `emptyHint` marks the field and shows this text for as long as it is empty.
export default function FormField({
  as: Control = 'input',
  label,
  name,
  id = name,
  errors = [],
  hint,
  emptyHint,
  onChange,
  ...controlProps
}) {
  const [isEmpty, setIsEmpty] = useState(!(controlProps.value ?? controlProps.defaultValue))
  const hasError = errors.length > 0
  const isMarked = Boolean(emptyHint) && isEmpty && !hasError
  const message = hasError ? errors.join(' ') : isMarked ? emptyHint : hint
  const colors = hasError
    ? 'border-red-500 bg-white'
    : isMarked
      ? 'border-amber-500 bg-amber-50'
      : 'border-slate-300 bg-white'

  function handleChange(event) {
    setIsEmpty(!event.target.value)
    onChange?.(event)
  }

  return (
    <div>
      <label htmlFor={id} className="mb-1 block text-sm font-medium">
        {label}
      </label>
      <Control
        id={id}
        name={name}
        required
        aria-invalid={hasError}
        aria-describedby={message ? `${id}-message` : undefined}
        className={`w-full rounded-lg border px-3 py-2.5 text-base focus:outline-2 focus:outline-indigo-600 ${colors}`}
        onChange={handleChange}
        {...controlProps}
      />
      {message && (
        <p
          id={`${id}-message`}
          className={`mt-1 text-sm ${
            hasError ? 'text-red-700' : isMarked ? 'text-amber-800' : 'text-slate-500'
          }`}
        >
          {message}
        </p>
      )}
    </div>
  )
}
