// `as` can be 'input', 'select' or 'textarea'. Options of a select go in `children`.
export default function FormField({
  as: Control = 'input',
  label,
  name,
  id = name,
  errors = [],
  hint,
  ...controlProps
}) {
  const hasError = errors.length > 0
  const message = hasError ? errors.join(' ') : hint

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
        className={`w-full rounded-lg border bg-white px-3 py-2.5 text-base focus:outline-2 focus:outline-indigo-600 ${
          hasError ? 'border-red-500' : 'border-slate-300'
        }`}
        {...controlProps}
      />
      {message && (
        <p
          id={`${id}-message`}
          className={`mt-1 text-sm ${hasError ? 'text-red-700' : 'text-slate-500'}`}
        >
          {message}
        </p>
      )}
    </div>
  )
}
