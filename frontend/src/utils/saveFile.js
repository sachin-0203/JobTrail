// Starts a browser download for data that is already loaded.
export function saveFile(blob, filename) {
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = filename
  link.click()
  // Some browsers start reading the file only after the click has finished.
  setTimeout(() => URL.revokeObjectURL(url), 10_000)
}
