import { beforeEach, expect, test, vi } from 'vitest'
import { apiRequest, publicRequest, setAccessToken, setSessionExpiredHandler } from './client.js'

const expired = vi.fn()
let validToken
let refreshStatus

function reply(status, data) {
  return new Response(data && JSON.stringify(data), { status })
}

// A tiny fake server: /auth/refresh hands out the valid token, the rest require it.
const fetchMock = vi.fn(async (url, { headers }) => {
  if (url === '/api/auth/refresh') {
    return refreshStatus === 200
      ? reply(200, { access: validToken })
      : reply(refreshStatus, { detail: 'No session' })
  }
  return headers.Authorization === `Bearer ${validToken}`
    ? reply(200, { ok: true })
    : reply(401, { detail: 'Bad token' })
})

const calls = (url) => fetchMock.mock.calls.filter(([called]) => called === url).length

beforeEach(() => {
  vi.stubGlobal('fetch', fetchMock)
  fetchMock.mockClear()
  expired.mockClear()
  setSessionExpiredHandler(expired)
  setAccessToken('old')
  validToken = 'new'
  refreshStatus = 200
})

test('sends the access token', async () => {
  setAccessToken('new')
  expect(await apiRequest('/thing')).toEqual({ ok: true })
  expect(calls('/api/auth/refresh')).toBe(0)
})

test('refreshes once and retries after a 401', async () => {
  expect(await apiRequest('/thing')).toEqual({ ok: true })
  expect(calls('/api/thing')).toBe(2)
  expect(calls('/api/auth/refresh')).toBe(1)
  expect(expired).not.toHaveBeenCalled()
})

test('requests that fail together share one refresh', async () => {
  await Promise.all([apiRequest('/a'), apiRequest('/b'), apiRequest('/c')])
  expect(calls('/api/auth/refresh')).toBe(1)
})

test('ends the session when the refresh is rejected', async () => {
  refreshStatus = 401
  await expect(apiRequest('/thing')).rejects.toMatchObject({ status: 401 })
  expect(calls('/api/thing')).toBe(1)
  expect(expired).toHaveBeenCalledOnce()
})

test('keeps the session when the refresh fails for another reason', async () => {
  refreshStatus = 500
  await expect(apiRequest('/thing')).rejects.toMatchObject({ status: 500 })
  expect(expired).not.toHaveBeenCalled()
})

test('a public request does not refresh on a 401', async () => {
  await expect(publicRequest('/auth/login', { method: 'POST', body: {} })).rejects.toMatchObject({
    status: 401,
    message: 'Bad token',
  })
  expect(calls('/api/auth/refresh')).toBe(0)
})
