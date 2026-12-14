import { useEffect, useRef } from 'react'

// Uses the browser's <dialog>, which keeps focus inside and closes on Escape.
export default function Modal({ title, onClose, size = 'max-w-2xl', children }) {
  const ref = useRef(null)

  useEffect(() => {
    const dialog = ref.current
    dialog.showModal()
    return () => dialog.close()
  }, [])

  function handleCancel(event) {
    event.preventDefault()
    onClose()
  }

  return (
    <dialog
      ref={ref}
      onCancel={handleCancel}
      aria-labelledby="modal-title"
      className={`m-auto max-h-dvh w-full ${size} bg-white p-4 backdrop:bg-slate-900/50 sm:max-h-[90dvh] sm:rounded-xl sm:p-6`}
    >
      <h2 id="modal-title" className="mb-4 text-xl font-semibold break-words">
        {title}
      </h2>
      {children}
    </dialog>
  )
}
