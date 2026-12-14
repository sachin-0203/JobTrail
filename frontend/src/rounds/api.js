import { apiRequest } from '../api/client.js'

// Empty date and time inputs give '', but the API expects null.
export function roundToPayload(formData) {
  const values = Object.fromEntries(formData)
  return { ...values, date: values.date || null, time: values.time || null }
}

// Returns the ids with the one at `index` moved up (-1) or down (+1).
export function moveId(ids, index, step) {
  const moved = [...ids]
  moved[index] = ids[index + step]
  moved[index + step] = ids[index]
  return moved
}

export function saveRound(applicationId, roundId, payload) {
  return roundId
    ? apiRequest(`/rounds/${roundId}`, { method: 'PATCH', body: payload })
    : apiRequest(`/applications/${applicationId}/rounds`, { method: 'POST', body: payload })
}

export async function deleteRound(id) {
  try {
    await apiRequest(`/rounds/${id}`, { method: 'DELETE' })
  } catch (error) {
    // Already deleted, for example in another tab.
    if (error.status !== 404) throw error
  }
}

export const reorderRounds = (applicationId, roundIds) =>
  apiRequest(`/applications/${applicationId}/rounds/reorder`, {
    method: 'POST',
    body: { round_ids: roundIds },
  })

export const addTypicalRounds = (applicationId) =>
  apiRequest(`/applications/${applicationId}/rounds/typical`, { method: 'POST' })

export const fetchUpcomingRounds = () => apiRequest('/rounds/upcoming')
export const fetchSummary = () => apiRequest('/dashboard/summary')
