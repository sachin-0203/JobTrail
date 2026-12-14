export const IMAGE_TYPES = ['image/png', 'image/jpeg', 'image/webp']
const MAX_IMAGE_BYTES = 5 * 1024 * 1024 // Matches backend/jobs/uploads.py.

// Returns a message for the user, or null when the file can be sent.
export function checkImage(file) {
  if (!IMAGE_TYPES.includes(file.type)) return 'Choose a PNG, JPG or WebP image.'
  if (file.size > MAX_IMAGE_BYTES) return 'The image is too large. The limit is 5 MB.'
  return null
}

// Returns the pasted image, or null when the paste is text and should work as usual.
// Some apps, such as Word, put both text and a picture of it on the clipboard.
export function getPastedImage(clipboardData) {
  if (clipboardData.getData('text/plain')) return null
  return [...clipboardData.files].find((file) => file.type.startsWith('image/')) ?? null
}
