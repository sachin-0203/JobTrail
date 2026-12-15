import { useEffect, useRef, useState } from 'react'
import ErrorMessage from '../components/ErrorMessage.jsx'
import { MAX_TEXT_LENGTH } from './api.js'
import { checkImage, getPastedImage, IMAGE_TYPES } from './imageFile.js'

function ImagePreview({ image, onRemove }) {
  const imgRef = useRef(null)

  useEffect(() => {
    const objectUrl = URL.createObjectURL(image)
    imgRef.current.src = objectUrl
    return () => URL.revokeObjectURL(objectUrl)
  }, [image])

  return (
    <div className="flex flex-col items-start gap-2 rounded-lg border border-slate-200 bg-white p-3">
      <img ref={imgRef} alt="Screenshot to extract from" className="max-h-72 max-w-full" />
      <button type="button" className="btn-secondary text-sm" onClick={onRemove}>
        Remove image
      </button>
    </div>
  )
}

export default function JobInput({ text, onTextChange, image, onImageChange, disabled }) {
  const [imageError, setImageError] = useState(null)
  const isTooLong = text.length > MAX_TEXT_LENGTH

  function chooseImage(file) {
    const error = checkImage(file)
    setImageError(error)
    if (!error) onImageChange(file)
  }

  // Listens on the whole page, so an image can be pasted without selecting the text area.
  useEffect(() => {
    if (disabled) return undefined
    function handlePaste(event) {
      const file = getPastedImage(event.clipboardData)
      if (!file) return
      event.preventDefault()
      chooseImage(file)
    }
    window.addEventListener('paste', handlePaste)
    return () => window.removeEventListener('paste', handlePaste)
  })

  function handleFile(event) {
    const [file] = event.target.files
    if (file) chooseImage(file)
    event.target.value = '' // So the same file can be chosen again after removing it.
  }

  return (
    <div className="flex flex-col gap-3">
      <div>
        <label htmlFor="job-text" className="mb-1 block text-sm font-medium">
          Job post
        </label>
        <textarea
          id="job-text"
          rows={10}
          value={text}
          disabled={disabled}
          aria-invalid={isTooLong}
          aria-describedby="job-text-message"
          placeholder="Paste the job post here, or paste a screenshot anywhere on this page"
          className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2.5 text-base focus:outline-2 focus:outline-indigo-600"
          onChange={(event) => onTextChange(event.target.value)}
        />
        <p
          id="job-text-message"
          className={`text-sm ${isTooLong ? 'text-red-700' : 'text-slate-500'}`}
        >
          {text.length.toLocaleString()} of {MAX_TEXT_LENGTH.toLocaleString()} characters
          {isTooLong && '. Shorten the text to extract it or to save it with the application.'}
        </p>
      </div>

      {image ? (
        <ImagePreview image={image} onRemove={() => onImageChange(null)} />
      ) : (
        <div>
          <label htmlFor="job-image" className="mb-1 block text-sm font-medium">
            Screenshot (PNG, JPG or WebP, up to 5 MB)
          </label>
          <input
            id="job-image"
            type="file"
            accept={IMAGE_TYPES.join(',')}
            disabled={disabled}
            className="w-full text-sm file:mr-3 file:rounded-lg file:border file:border-slate-300 file:bg-white file:px-4 file:py-2.5 file:font-medium"
            onChange={handleFile}
          />
        </div>
      )}
      {imageError && <ErrorMessage>{imageError}</ErrorMessage>}

      <p className="text-sm text-slate-600">
        Pasted text and screenshots are sent to an AI provider to extract details. Images are not
        stored.
      </p>
    </div>
  )
}
