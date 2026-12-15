// The access token lives only in memory. The refresh token is in an httpOnly
// cookie that JavaScript cannot read.
let accessToken = null
let refreshInProgress = null
let onSessionExpired = () => {}

export class ApiError extends Error {
  constructor(status, data) {
    super(data?.detail ?? 'Something went wrong. Please try again.')
    this.status = status
    this.data = data
  }
}

export function setAccessToken(token) {
  accessToken = token
}

// Called when the session cannot be refreshed and the user must log in again.
export function setSessionExpiredHandler(handler) {
  onSessionExpired = handler
}

// `body` is sent as JSON, or as it is when it is FormData (for file uploads).
// With `asFile`, a successful reply is returned as a Blob instead of JSON.
async function send(path, { method = 'GET', body, asFile = false } = {}) {
  const isJson = body !== undefined && !(body instanceof FormData)
  const headers = {}
  if (isJson) headers['Content-Type'] = 'application/json'
  if (accessToken) headers.Authorization = `Bearer ${accessToken}`

  let response
  try {
    response = await fetch(`/api${path}`, {
      method,
      headers,
      body: isJson ? JSON.stringify(body) : body,
    })
  } catch {
    throw new ApiError(0, { detail: 'Cannot reach the server. Check your connection.' })
  }

  if (asFile && response.ok) return response.blob()

  // Error pages and empty responses are not JSON.
  const data = await response.json().catch(() => null)
  if (!response.ok) throw new ApiError(response.status, data)
  return data
}

async function requestNewAccessToken() {
  const data = await send('/auth/refresh', { method: 'POST' })
  accessToken = data.access
}

// Each refresh token works once, so refreshes must not overlap. The shared
// promise covers this tab and the browser lock covers other tabs.
export function refreshSession() {
  refreshInProgress ??= (
    globalThis.navigator?.locks
      ? navigator.locks.request('job-tracker-refresh', requestNewAccessToken)
      : requestNewAccessToken()
  ).finally(() => {
    refreshInProgress = null
  })
  return refreshInProgress
}

// For login, register and logout, where a 401 does not mean an expired token.
export const publicRequest = send

// For everything else. On a 401, refreshes once and retries the request once.
export async function apiRequest(path, options) {
  try {
    return await send(path, options)
  } catch (error) {
    if (error.status !== 401) throw error
  }

  try {
    await refreshSession()
    return await send(path, options)
  } catch (error) {
    if (error.status === 401) {
      accessToken = null
      onSessionExpired()
    }
    throw error
  }
}
