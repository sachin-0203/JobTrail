import { expect, test } from 'vitest'
import { exportPath, formToPayload, listPath } from './api.js'

test('listPath leaves out empty filters and the first page', () => {
  expect(listPath({ search: ' ', status: '', page: 1 })).toBe('/applications')
})

test('listPath trims and encodes the search text', () => {
  expect(listPath({ search: ' C++ & Go ', status: 'applied', page: 2 })).toBe(
    '/applications?search=C%2B%2B+%26+Go&status=applied&page=2',
  )
})

test('exportPath keeps the filters but not the page', () => {
  expect(exportPath({ search: 'go', status: 'offer', page: 3 })).toBe(
    '/applications/export?search=go&status=offer',
  )
})

test('formToPayload sends empty dates as null and keeps other values', () => {
  const form = new FormData()
  form.set('role', 'Engineer')
  form.set('location', '')
  form.set('deadline', '')
  form.set('applied_on', '2030-01-15')
  expect(formToPayload(form)).toEqual({
    role: 'Engineer',
    location: '',
    deadline: null,
    applied_on: '2030-01-15',
  })
})
