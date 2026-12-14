import { apiRequest } from '../api/client.js'

export const MAX_TEXT_LENGTH = 20000 // Matches MAX_SOURCE_TEXT in backend/jobs/serializers.py.

export function extractJob({ text, image }) {
  const body = new FormData()
  if (text.trim()) body.set('text', text)
  if (image) body.set('image', image)
  return apiRequest('/extract', { method: 'POST', body })
}

// A 400 has its messages by field, such as { image: ['Too large.'] }.
export function extractErrorMessage(error) {
  if (error.status !== 400 || !error.data) return error.message
  return Object.values(error.data).flat().join(' ')
}

export function roundsToPayload(rounds) {
  return rounds.map(({ name, date, time, result }) => ({
    name,
    date: date || null,
    time: time || null,
    result,
  }))
}
