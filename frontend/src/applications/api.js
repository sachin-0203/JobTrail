import { apiRequest } from '../api/client.js'

function withFilters(path, { search, status, page }) {
  const params = new URLSearchParams()
  if (search.trim()) params.set('search', search.trim())
  if (status) params.set('status', status)
  if (page > 1) params.set('page', page)
  const query = params.toString()
  return query ? `${path}?${query}` : path
}

export const listPath = (filters) => withFilters('/applications', filters)
export const exportPath = ({ search, status }) =>
  withFilters('/applications/export', { search, status })

// An empty date input gives '', but the API expects null for "no date".
export function formToPayload(formData) {
  const values = Object.fromEntries(formData)
  return { ...values, deadline: values.deadline || null, applied_on: values.applied_on || null }
}

const detailPath = (id) => `/applications/${encodeURIComponent(id)}`

export const fetchApplications = (filters) => apiRequest(listPath(filters))
export const fetchApplication = (id) => apiRequest(detailPath(id))
export const fetchCsv = (filters) => apiRequest(exportPath(filters), { asFile: true })
export const fetchCompanies = () => apiRequest('/companies')

export function saveApplication(id, payload) {
  return id
    ? apiRequest(detailPath(id), { method: 'PATCH', body: payload })
    : apiRequest('/applications', { method: 'POST', body: payload })
}

export async function deleteApplication(id) {
  try {
    await apiRequest(detailPath(id), { method: 'DELETE' })
  } catch (error) {
    // Already deleted, for example in another tab.
    if (error.status !== 404) throw error
  }
}
