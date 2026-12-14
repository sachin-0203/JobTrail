export default function FormField({ label, name, errors = [], hint, ...inputProps }) {
  const hasError = errors.length > 0
  const message = hasError ? errors.join(' ') : hint

  return (
    <div>
      <label htmlFor={name} className="mb-1 block text-sm font-medium">
        {label}
      </label>
      <input
        id={name}
        name={name}
        required
        aria-invalid={hasError}
        aria-describedby={message ? `${name}-message` : undefined}
        className={`w-full rounded-lg border bg-white px-3 py-2.5 text-base focus:outline-2 focus:outline-indigo-600 ${
          hasError ? 'border-red-500' : 'border-slate-300'
        }`}
        {...inputProps}
      />
      {message && (
        <p
          id={`${name}-message`}
          className={`mt-1 text-sm ${hasError ? 'text-red-700' : 'text-slate-500'}`}
        >
          {message}
        </p>
      )}
    </div>
  )
}
